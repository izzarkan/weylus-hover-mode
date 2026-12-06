# Weylus Hover Mode

A small, version-locked binary patch that changes one tested Linux x86-64 build of [Weylus Community Edition](https://github.com/electronstudio/WeylusCommunityEdition) to behave as a **hover-only stylus pointer**.

The patch suppresses the stylus contact flag and pressure output in the tested binary while preserving observed hover coordinates, proximity, and tilt events. It does not modify Weylus source code and is not a general-purpose patch for arbitrary Weylus versions.

> **Status: experimental proof of concept.** The known-good result was tested with a Samsung Galaxy S23 Ultra S Pen, Weylus Community Edition on Fedora Linux, and a Niri Wayland session. Other hardware, distributions, compositor sessions, and Weylus builds are untested.

## What it does

The patch replaces 12 bytes at two file offsets in one exact binary:

| File offset | Original bytes | Replacement |
|---|---|---|
| `0xC78FD4` | `c6 83 09 01 00 00 01` | seven `90` (NOP) bytes |
| `0xC78FF0` | `e8 fb ed ff ff` | five `90` (NOP) bytes |

The patcher checks the entire input SHA256 **and** the expected bytes at both offsets. It refuses unknown builds. It writes a separate output file and never patches the input in place.

Check the docs [here](docs/reverse-engineering.md)

## Requirements

- Linux x86-64 Weylus Community Edition binary matching the tested SHA256 below
- Python 3.10+ (standard library only)

Tested original binary SHA256:

```text
8533329fdfc84802b3a7008f37ce23d1300783932d6f664546ebf04295b4be03
```

Known-good patched binary SHA256:

```text
d140ff471b3c64ebd573d5591556d0a706341cb9faec5d92181f274fd71e19f2
```

## Usage

Obtain Weylus Community Edition from its upstream project. This repository does not distribute the Weylus binary.

```bash
python3 patch.py /path/to/weylus
```

By default, this creates `/path/to/weylus.hover-only` and leaves the original untouched. To choose an output path:

```bash
python3 patch.py /path/to/weylus --output /path/to/weylus-hover-only
```

Verify either binary:

```bash
python3 verify.py /path/to/weylus
python3 verify.py /path/to/weylus.hover-only
```

Run the patched copy using the same options you normally use with Weylus, for example:

```bash
./weylus.hover-only --wayland-support --bind-address 0.0.0.0 --access-code "$ACCESS_CODE" --auto-start
```

Use a trusted local network and an access code. Follow Weylus CE's upstream security guidance.

## Expected behavior

On the tested setup, `evtest` on the generated `Weylus Stylus` device showed:

- `ABS_X` / `ABS_Y`: still emitted
- `BTN_TOOL_PEN`: still emitted for proximity
- tilt events: still emitted
- `BTN_TOUCH`: no runtime events observed during the test
- `ABS_PRESSURE`: no runtime events observed during the test

The device may still *advertise* `BTN_TOUCH` and `ABS_PRESSURE` as capabilities. The test result is that those events were not emitted during the tested interaction sequence; it does not remove the capability declarations from the device.

## Limitations

- Exact-build-only: any different binary hash is rejected, even if it may be compatible.
- The patch uses fixed file offsets and x86-64 machine code.
- It does not change the separate Weylus multitouch device.
- It has been tested with one S Pen/device/software setup; do not assume universal compatibility.
- A future Weylus update may require fresh reverse engineering and a new verified patch definition.

## Reversing the change

The original binary is never overwritten. To revert, stop using the patched output and launch your original `weylus` binary again.

## Attribution

Weylus Community Edition is a separate upstream project maintained at <https://github.com/electronstudio/WeylusCommunityEdition>. This repository is an unofficial third-party patch utility and is not affiliated with or endorsed by its maintainers. Obtain and use Weylus CE under the terms of its own license. Do not redistribute a modified Weylus binary without checking and complying with the upstream license and applicable distribution terms.

## Contributing

Please include the exact Weylus CE build/release, architecture, original binary SHA256, hardware, desktop/compositor, and `evtest` evidence when reporting compatibility or proposing support for another build.
