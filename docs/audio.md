# Audio output and iPad 3/4 speakers

The PCB800869 has an audio output, and the stock firmware keeps an Audio page in the OSD and advertises stereo
LPCM audio in both EDIDs (HDMI and USB-C). The reference panel has no speakers, so the default full patch set
removes the Audio page and strips the audio blocks from both EDIDs (`audio` feature).

To keep audio, leave that feature out:

```
python3 tools/rtd_patcher.py build backup.bin out --exclude audio
```

The `edid` feature itself keeps the CTA Audio Data Block (LPCM) and Speaker Allocation block; `audio` is the
feature that removes them (manifest group `edid_noaudio`) together with the Audio page. With `--exclude audio`
the corrected EDID is still applied, the EDIDs keep LPCM audio, the Audio page stays, and `+ / −` with the menu
closed stays volume instead of brightness. This was tested on the board with the original iPad 3/4 speakers.

## iPad 3/4 speaker wiring (tested)

The iPad 3/4 speaker pair has a 6-wire cable. Only the four outer wires are used and go to a **4-pin JST MX
1.25 mm** connector:

| wire | use |
|---|---|
| 1–2 | one speaker (outer pair) |
| 3–4 | the two middle black wires: joined together in the original connector, not used |
| 5–6 | the other speaker (outer pair) |

For each speaker, the grey wire is `+` and its matching black wire is `−`. The speakers are **4 Ω**; their power
rating was not measured. Check polarity and start at low volume.

![Test setup: Samsung LTN097QL01 panel, original iPad 3/4 speakers and PCB800869 board](images/pcb800869-ltn097ql01-ipad3-speakers.jpg)

Test setup with the Samsung LTN097QL01 panel, the original iPad 3/4 speakers and the PCB800869 board.

## Notes

- On the test board, with these speakers, a faint electrical whine coupled from the backlight PWM was audible at
  brightness below 100 % and disappeared at 100 % (where the backlight PWM is steady). It is not harmful;
  see [backlight-adapter.md](backlight-adapter.md).
