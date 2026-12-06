# Reverse-engineering notes

These notes document the tested binary patch. They are not a complete description of Weylus internals.

## Tested artifacts

- Original file SHA256: `8533329fdfc84802b3a7008f37ce23d1300783932d6f664546ebf04295b4be03`
- Patched file SHA256: `d140ff471b3c64ebd573d5591556d0a706341cb9faec5d92181f274fd71e19f2`
- File size: 38,955,776 bytes

The original `weylus` and `weylus.original` files supplied for this work were byte-for-byte identical. The patched copy differed in exactly 12 bytes, grouped into two contiguous regions:

| File offset | Original | Patched |
|---|---|---|
| `0xC78FD4` | `c6 83 09 01 00 00 01` | `90 90 90 90 90 90 90` |
| `0xC78FF0` | `e8 fb ed ff ff` | `90 90 90 90 90` |

The changes correspond to virtual addresses `0xC79FD4` and `0xC79FF0` in the inspected PIE ELF mapping used during the investigation. The first instruction sequence set an internal contact-state byte; the second was a call identified in the disassembly as sending the stylus `BTN_TOUCH` press event.

## Event-level observation

During the recorded test on `/dev/input/event21` (`Weylus Stylus`), the patched binary continued to emit coordinates, pen-proximity and tilt events. No runtime `BTN_TOUCH` or `ABS_PRESSURE` events were observed in that capture. The device capability list still advertised those event codes.

`/dev/input/event23` (`Weylus Touch`) did not receive S Pen events in the user's test. The reverse-engineering investigation identified it as a separate multitouch device path; this patch targets the stylus path, not the multitouch path.

## Scope

All conclusions above apply to the exact tested binary hash only. Re-check the binary, disassembly, and event traces before adding support for another build.
