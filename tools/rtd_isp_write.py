#!/usr/bin/env python3
"""Patch one 4 KB sector of a Realtek RTD scaler's SPI flash over DDC ISP (I2C 0x4A).

Register semantics from the Realtek EMCU map and the SDK flash driver; the erase/program flow
follows naorunaoru/rtdflash (MIT). In ISP mode the I2C sub-address is the FFxx low byte.
  FF60 COMMON_INST_EN: bits 7-5 type (001 opcode only, 010 read, 011 write+data, 101 erase+addr),
       bits 4-3 / 2-1 byte counts, bit 0 go.   FF61 opcode.   FF64-66 address / data.
  FF67-69 read port.   FF62 WREN opcode.   FF6D program opcode.   FF71 program length - 1.
  FF6F: bit 7 ISP mode, bit 4 page buffer ready, bit 5 start program (self-clearing).
  FFEE = 02 leaves ISP and restarts the MCU.

  status                              read-only: JEDEC ID, SR1/SR2, program registers, WP pin
  unprotect-test                      WP pin high, clear block protection, read back, restore
                                      SR1/SR2 and WP; touches no data
  patch SECTOR NEW.bin ORIG.bin       erase + program one sector; refuses unless the flash sector
                                      equals ORIG.bin; verifies; on a verify mismatch or an error rewrites
                                      ORIG.bin; always restores the original status registers and WP
  patch-set DIR [--revert]            every sector_XXXXX_new.bin / sector_XXXXX_orig.bin pair in DIR, in one ISP
                                      session: first checks that each flash sector equals ORIG (or already NEW)
                                      and writes nothing otherwise; then writes and verifies them, sectors that
                                      only fill erased (FF) bytes first; on a failure it writes ORIG back to
                                      every sector written so far (all or nothing); the MCU restarts only at the
                                      end. --revert swaps NEW and ORIG (undo a set)

If a sector cannot be put back to a known state (a write and every restore failed), the scaler is LEFT IN ISP MODE
and the MCU is not restarted: keep the board powered and run the same command again. A sector that holds only FF
bytes and bytes of the content being written (an interrupted write) is accepted and rewritten.

The flash write-protect pin is MCU GPIO FE02 (pin 29, 0 = protected), reached in ISP mode through
the scaler indirect port (F4 = register, F5 = data; register 9F selects the page).
"""
import argparse, hashlib, os, re, sys, time
from rtd_isp_read import Bus, ISP, enter_isp, resume, jedec

SECTOR = 0x1000
PAGE = 0x100


def cmd(b, en, op, data=()):
    """Common instruction: FF60 = en, FF61 = op, data bytes to 64.., go, wait for bit 0 to clear."""
    b.w(0x60, en)
    b.w(0x61, op)
    for i, v in enumerate(data):
        b.w(0x64 + i, v)
    b.w(0x60, en | 1)
    for _ in range(500):
        if not (b.r(0x60)[0] & 1):
            return
        time.sleep(0.001)
    raise RuntimeError('common instruction %02X did not finish' % op)


def sreg_read(b, reg):
    b.w(0xF4, reg)
    return b.r(0xF5)[0]


def sreg_write(b, reg, val):
    b.w(0xF4, reg)
    b.w(0xF5, val)


def wp_get(b):
    page = sreg_read(b, 0x9F)
    sreg_write(b, 0x9F, 0xFE)
    v = sreg_read(b, 0x02)
    sreg_write(b, 0x9F, page)
    return v


def wp_set(b, val):
    page = sreg_read(b, 0x9F)
    sreg_write(b, 0x9F, 0xFE)
    sreg_write(b, 0x02, val)
    sreg_write(b, 0x9F, page)


def wrsr(b, sr1, sr2):
    cmd(b, 0x70, 0x01, (sr1, sr2))                                # WREN (FF62) + 01 SR1 SR2
    wait_wip(b)


def rdsr(b, op=0x05):
    cmd(b, 0x42, op)
    return b.r(0x67)[0]


def wait_wip(b, timeout=3.0):
    t = time.time()
    while time.time() - t < timeout:
        if not (rdsr(b) & 1):
            return
        time.sleep(0.005)
    raise RuntimeError('flash busy (WIP) timeout')


def read(b, addr, length):
    data = bytearray()
    prev = (addr - 1) & 0xFFFFFF
    b.w(0x64, prev >> 16 & 0xFF); b.w(0x65, prev >> 8 & 0xFF); b.w(0x66, prev & 0xFF)
    b.w(0x6A, 0x03)
    b.r(0x70, 1)
    while len(data) < length:
        data += b.r(0x70, min(256, length - len(data)))
    return bytes(data)


def erase_sector(b, addr):
    cmd(b, 0x20, 0x06)                                            # WREN
    b.w(0x64, addr >> 16 & 0xFF); b.w(0x65, addr >> 8 & 0xFF); b.w(0x66, 0)
    b.w(0x60, 0xB8); b.w(0x61, 0x20); b.w(0x60, 0xB9)             # 4 KB sector erase at 64-66
    for _ in range(500):
        if not (b.r(0x60)[0] & 1):
            break
        time.sleep(0.001)
    else:
        raise RuntimeError('sector erase command did not finish')
    wait_wip(b)


def program_page(b, addr, page):
    b.w(0x62, 0x06); b.w(0x6D, 0x02); b.w(0x71, 0xFF); b.w(0x66, 0x00)
    b.w(0x64, addr >> 16 & 0xFF); b.w(0x65, addr >> 8 & 0xFF)
    for _ in range(500):
        if b.r(0x6F)[0] & 0x10:
            break
        time.sleep(0.001)
    else:
        raise RuntimeError('page buffer not ready')
    b.xfer(ISP, [0x70, *page])
    b.w(0x6F, b.r(0x6F)[0] | 0x20)
    for _ in range(500):
        if not (b.r(0x6F)[0] & 0x20):
            break
        time.sleep(0.001)
    else:
        raise RuntimeError('page program did not finish')
    wait_wip(b)


def write_sector(b, addr, data):
    erase_sector(b, addr)
    if read(b, addr, SECTOR) != b'\xff' * SECTOR:
        raise RuntimeError('sector not blank after erase')
    for off in range(0, SECTOR, PAGE):
        page = data[off:off + PAGE]
        if page != b'\xff' * PAGE:
            program_page(b, addr + off, page)
    return read(b, addr, SECTOR)


def interrupted(cur, data):
    """True if cur can be the result of an erase + partial program of data: every byte is FF or data's byte."""
    return all(c == 0xFF or c == d for c, d in zip(cur, data))


def sector_state(cur, new, orig):
    if cur == new:
        return 'new'
    if cur == orig:
        return 'orig'
    if interrupted(cur, new) or interrupted(cur, orig):
        return 'interrupted'
    return 'other'


def fills_only(new, orig):
    """True if every changed byte was FF (code put into erased space, nothing the old firmware runs changes)."""
    return all(o == 0xFF for n, o in zip(new, orig) if n != o)


def write_checked(b, addr, data, tries=1):
    """Write data to a sector and read it back. Returns True when the flash holds data; never raises for flash
    or bus errors (they are printed)."""
    for t in range(tries):
        try:
            got = write_sector(b, addr, data)
            if got == data:
                return True
            bad = [i for i in range(SECTOR) if got[i] != data[i]]
            print('  VERIFY FAIL at 0x%06X: %d bytes differ (first +0x%03X)' % (addr, len(bad), bad[0]))
        except (Exception, KeyboardInterrupt) as e:
            print('  WRITE ERROR at 0x%06X: %s' % (addr, e or type(e).__name__))
    return False


def put_back(b, addr, orig):
    """Write ORIG to a sector, three tries. Returns True on success."""
    print('  restoring 0x%06X ...' % addr, flush=True)
    ok = write_checked(b, addr, orig, tries=3)
    print('  RESTORE', 'PASS' if ok else 'FAIL')
    return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument('-b', '--bus', type=int, default=2)
    p.add_argument('cmd', choices=['status', 'unprotect-test', 'patch', 'patch-set'])
    p.add_argument('args', nargs='*')
    p.add_argument('--revert', action='store_true', help='patch-set: write ORIG where the flash holds NEW')
    a = p.parse_args()
    nargs = {'status': 0, 'unprotect-test': 0, 'patch': 3, 'patch-set': 1}[a.cmd]
    if len(a.args) != nargs:
        p.error('%s takes %d argument(s): see the usage at the top of this file' % (a.cmd, nargs))
    pairs = []
    if a.cmd == 'patch-set':
        d = a.args[0]
        for f in sorted(os.listdir(d)):
            m = re.match(r'sector_([0-9a-fA-F]+)_new\.bin$', f)
            if not m:
                continue
            addr = int(m.group(1), 16)
            new = open(os.path.join(d, f), 'rb').read()
            of = os.path.join(d, 'sector_%s_orig.bin' % m.group(1))
            if not os.path.exists(of):
                sys.exit('%s has no matching %s' % (f, os.path.basename(of)))
            orig = open(of, 'rb').read()
            if addr % SECTOR or len(new) != SECTOR or len(orig) != SECTOR:
                sys.exit('%s: sector address must be 4 KB aligned and both files exactly 4096 bytes' % f)
            pairs.append((addr, orig, new) if a.revert else (addr, new, orig))
        pairs.sort(key=lambda x: (not fills_only(x[1], x[2]), x[0]))   # new code into free space first, hooks after
        if not pairs:
            sys.exit('no sector_XXXXX_new.bin / _orig.bin pairs in ' + d)
        print('%d sectors: %s' % (len(pairs), ' '.join('%05X' % x[0] for x in pairs)))
    if a.cmd == 'patch':
        addr = int(a.args[0], 0)
        new, orig = open(a.args[1], 'rb').read(), open(a.args[2], 'rb').read()
        if addr % SECTOR or len(new) != SECTOR or len(orig) != SECTOR:
            sys.exit('sector address must be 4 KB aligned and both files exactly 4096 bytes')
        print('new  sha256', hashlib.sha256(new).hexdigest())
        print('orig sha256', hashlib.sha256(orig).hexdigest())
    b = Bus(a.bus)
    keep_isp = []                                   # sectors in an unknown state: do not restart the MCU
    enter_isp(b)
    try:
        jid = jedec(b)
        print('JEDEC ID:', jid.hex(' '))
        known = jid == bytes.fromhex('5e6014')
        sr1 = rdsr(b, 0x05)
        if known:
            sr2 = rdsr(b, 0x35)
            print('SR1 %02X  SR2 %02X  (BP bits SR1[4:2] = %d, SRP0 %d)' % (sr1, sr2, sr1 >> 2 & 7, sr1 >> 7))
        else:
            # 35h reads SR2 only on some chips; on others (e.g. Macronix) it switches the flash to quad I/O
            # and the board stays dark until it is powered off
            print('SR1 %02X  (SR2 not read: unknown flash chip)' % sr1)
        print('regs 62=%02X 63=%02X 6D=%02X 6F=%02X 71=%02X' % tuple(b.r(r)[0] for r in (0x62, 0x63, 0x6D, 0x6F, 0x71)))
        wp0 = wp_get(b)
        print('WP pin FE02 = %02X' % wp0)
        if a.cmd == 'status':
            return
        if not known:
            sys.exit('unexpected flash ID, refusing')
        if a.cmd == 'patch-set':
            todo = []
            for addr, new, orig in pairs:
                cur = read(b, addr, SECTOR)
                st = sector_state(cur, new, orig)
                if st == 'new':
                    print('  %05X already NEW' % addr)
                    continue
                if st == 'interrupted':
                    print('  %05X holds an interrupted write: it will be rewritten' % addr)
                elif st == 'other':
                    sys.exit('  %05X differs from both ORIG and NEW (%s): nothing written'
                             % (addr, hashlib.sha256(cur).hexdigest()[:16]))
                todo.append((addr, new, orig))
            if not todo:
                print('every sector already holds NEW; nothing to do')
                return
            print('%d sectors to write' % len(todo))
        try:
            wp_set(b, 0x01)
            wrsr(b, 0x00, sr2)
            u1, u2 = rdsr(b, 0x05), rdsr(b, 0x35)
            print('unprotected: SR1 %02X SR2 %02X' % (u1, u2))
            if u1 & 0x1C:
                sys.exit('could not clear block protection, nothing erased')
            if a.cmd == 'unprotect-test':
                return
            if a.cmd == 'patch-set':
                ok = do_patch_set(b, todo, keep_isp)
            else:
                ok = do_patch(b, int(a.args[0], 0), new, orig, keep_isp)
        finally:
            restore_protection(b, sr1, sr2, wp0)
        if not ok:
            sys.exit(1)
    finally:
        if keep_isp:
            print('\nSECTOR(S) %s HOLD NEITHER ORIG NOR NEW. The scaler is left in ISP mode and the MCU is not restarted.\n'
                  'Keep the board powered and the cable connected, and run the same command again: it rewrites an\n'
                  'interrupted sector. Last resort: write your backup with an SPI programmer.'
                  % ' '.join('%05X' % x for x in keep_isp))
        else:
            resume(b)


def restore_protection(b, sr1, sr2, wp0):
    """Put back the status registers and the WP pin; each step is tried even if an earlier one fails."""
    r1 = r2 = None
    try:
        wrsr(b, sr1, sr2)
        r1, r2 = rdsr(b, 0x05), rdsr(b, 0x35)
    except Exception as e:
        print('could not restore SR1/SR2: %s' % e)
    try:
        wp_set(b, wp0)
        wp = '%02X' % wp_get(b)
    except Exception as e:
        wp = 'not restored (%s)' % e
    print('protection restored: SR1 %s SR2 %s (%s), WP %s' % (
        '--' if r1 is None else '%02X' % r1, '--' if r2 is None else '%02X' % r2,
        'OK' if (r1, r2) == (sr1, sr2) else 'MISMATCH', wp))


def do_patch_set(b, todo, keep_isp):
    """Write every sector; on a failure put ORIG back into the failed sector and every sector written before it
    (newest first), so the board is either fully patched or unchanged. Returns True on success."""
    done = []
    for n, (addr, new, orig) in enumerate(todo):
        print('writing sector 0x%06X (%d/%d) ...' % (addr, n + 1, len(todo)), flush=True)
        if write_checked(b, addr, new):
            print('  VERIFY PASS')
            done.append((addr, orig))
            continue
        print('sector 0x%06X failed: putting ORIG back into it and the %d sector(s) written before it' % (addr, len(done)))
        for x, o in [(addr, orig)] + done[::-1]:
            if not put_back(b, x, o):
                keep_isp.append(x)
        if keep_isp:
            return False
        print('stopped: the flash holds the original content again (nothing changed).')
        return False
    print('ALL %d SECTORS VERIFIED' % len(todo))
    return True


def do_patch(b, addr, new, orig, keep_isp):
    cur = read(b, addr, SECTOR)
    st = sector_state(cur, new, orig)
    if st == 'new':
        print('sector already contains NEW; nothing to do')
        return True
    if st == 'other':
        sys.exit('flash sector differs from ORIG (%s), refusing' % hashlib.sha256(cur).hexdigest())
    if st == 'interrupted':
        print('sector holds an interrupted write: it will be rewritten')
    print('writing sector 0x%06X ...' % addr)
    if write_checked(b, addr, new):
        print('VERIFY PASS')
        return True
    if not put_back(b, addr, orig):
        keep_isp.append(addr)
    return False


if __name__ == '__main__':
    main()
