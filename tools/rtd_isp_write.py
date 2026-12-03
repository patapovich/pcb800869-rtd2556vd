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
                                      equals ORIG.bin; verifies; on any mismatch rewrites ORIG.bin;
                                      always restores the original status registers and WP
  patch-set DIR [--revert]            every sector_XXXXX_new.bin / sector_XXXXX_orig.bin pair in DIR, in one ISP
                                      session: first checks that each flash sector equals ORIG (or already NEW)
                                      and writes nothing otherwise; then writes and verifies them in address order;
                                      stops at the first failure (that sector is restored); the MCU restarts only
                                      at the end. --revert swaps NEW and ORIG (undo a set)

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


def main():
    p = argparse.ArgumentParser()
    p.add_argument('-b', '--bus', type=int, default=2)
    p.add_argument('cmd', choices=['status', 'unprotect-test', 'patch', 'patch-set'])
    p.add_argument('args', nargs='*')
    p.add_argument('--revert', action='store_true', help='patch-set: write ORIG where the flash holds NEW')
    a = p.parse_args()
    b = Bus(a.bus)
    pairs = []
    if a.cmd == 'patch-set':
        d = a.args[0]
        for f in sorted(os.listdir(d)):
            m = re.match(r'sector_([0-9a-fA-F]+)_new\.bin$', f)
            if not m:
                continue
            addr = int(m.group(1), 16)
            new = open(os.path.join(d, f), 'rb').read()
            orig = open(os.path.join(d, 'sector_%s_orig.bin' % m.group(1)), 'rb').read()
            if addr % SECTOR or len(new) != SECTOR or len(orig) != SECTOR:
                sys.exit('%s: sector address must be 4 KB aligned and both files exactly 4096 bytes' % f)
            pairs.append((addr, orig, new) if a.revert else (addr, new, orig))
        pairs.sort()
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
    enter_isp(b)
    try:
        jid = jedec(b)
        print('JEDEC ID:', jid.hex(' '))
        sr1, sr2 = rdsr(b, 0x05), rdsr(b, 0x35)
        print('SR1 %02X  SR2 %02X  (BP bits SR1[4:2] = %d, SRP0 %d)' % (sr1, sr2, sr1 >> 2 & 7, sr1 >> 7))
        print('regs 62=%02X 63=%02X 6D=%02X 6F=%02X 71=%02X' % tuple(b.r(r)[0] for r in (0x62, 0x63, 0x6D, 0x6F, 0x71)))
        wp0 = wp_get(b)
        print('WP pin FE02 = %02X' % wp0)
        if a.cmd == 'status':
            return
        if jid != bytes.fromhex('5e6014'):
            sys.exit('unexpected flash ID, refusing')
        if a.cmd == 'patch-set':
            todo = []
            for addr, new, orig in pairs:
                cur = read(b, addr, SECTOR)
                if cur == new:
                    print('  %05X already NEW' % addr)
                elif cur == orig:
                    todo.append((addr, new, orig))
                else:
                    sys.exit('  %05X differs from both ORIG and NEW (%s): nothing written'
                             % (addr, hashlib.sha256(cur).hexdigest()[:16]))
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
                do_patch_set(b, todo)
            else:
                do_patch(b, addr, new, orig)
        finally:
            wrsr(b, sr1, sr2)
            r1, r2 = rdsr(b, 0x05), rdsr(b, 0x35)
            wp_set(b, wp0)
            print('protection restored: SR1 %02X SR2 %02X (%s), WP %02X' % (
                r1, r2, 'OK' if (r1, r2) == (sr1, sr2) else 'MISMATCH', wp_get(b)))
    finally:
        resume(b)


def do_patch_set(b, todo):
    for n, (addr, new, orig) in enumerate(todo):
        print('writing sector 0x%06X (%d/%d) ...' % (addr, n + 1, len(todo)), flush=True)
        got = write_sector(b, addr, new)
        if got == new:
            print('  VERIFY PASS')
            continue
        bad = [i for i in range(SECTOR) if got[i] != new[i]]
        print('  VERIFY FAIL: %d bytes differ (first +0x%03X); restoring ORIG' % (len(bad), bad[0]))
        got = write_sector(b, addr, orig)
        print('  RESTORE', 'PASS' if got == orig else 'FAIL - keep the backup, use an SPI programmer')
        done = [x[0] for x in todo[:n]]
        print('stopped. Written before the failure: %s. Run the same command again to continue, or with --revert '
              'to undo them.' % (' '.join('%05X' % x for x in done) or 'none'))
        sys.exit(1)
    print('ALL %d SECTORS VERIFIED' % len(todo))


def do_patch(b, addr, new, orig):
    if True:
        cur = read(b, addr, SECTOR)
        if cur == new:
            print('sector already contains NEW; nothing to do'); return
        if cur != orig:
            sys.exit('flash sector differs from ORIG (%s), refusing' % hashlib.sha256(cur).hexdigest())
        print('writing sector 0x%06X ...' % addr)
        got = write_sector(b, addr, new)
        if got == new:
            print('VERIFY PASS')
            return
        bad = [i for i in range(SECTOR) if got[i] != new[i]]
        print('VERIFY FAIL: %d bytes differ (first +0x%03X); restoring ORIG' % (len(bad), bad[0]))
        got = write_sector(b, addr, orig)
        print('RESTORE', 'PASS' if got == orig else 'FAIL - keep the backup, use an SPI programmer')
        sys.exit(1)


if __name__ == '__main__':
    main()
