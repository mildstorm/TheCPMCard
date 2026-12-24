# ALS The CP/M Card for MAME and AppleWin

[한국어](README.md) | [English](README.en.md)

<p align="center">
  <img src="photos/Scan_20261112_233251.jpg" alt="Advanced Logic Systems The CP/M Card (Apple II slot card, Z80B)" width="420"><br>
  <em>Advanced Logic Systems "The CP/M Card" — Z80B 6 MHz + 64K CP/M card for the Apple II (PCB 08-83)</em>
</p>

This repository provides the changes needed to add the ALS The CP/M Card to MAME and to AppleWin, along with CP/M disk images and reference documents. The two ports are independent and live in separate folders. Neither emulator's full source tree is included.

## Folder layout

| Folder | For | Contents |
|--------|-----|----------|
| `mame/` | MAME | card sources, MAME patches, screenshot |
| `applewin/` | AppleWin | card sources, AppleWin patch, screenshot |
| `CPM/` | both | CP/M disk images and card reference documents (schematic PDF and more) |
| `photos/` | both | photos of a real card (component and solder side scans plus close-ups) |

**MAME (`mame/`)**

- `mame/src/devices/bus/a2bus/a2cpmcard.cpp` and `a2cpmcard.h`: the 6 MHz Z80B card, onboard RAM, Apple II memory and DMA access, bank switching, and slot control
- `mame/src/lib/formats/fdi_dsk.cpp`: a wrapper that reuses MAME's PC-98 FDI format implementation
- `mame/patches/mame-cpmcard.patch`: adds the card files to MAME's build, registers the card in Apple II slots, and adds `/IRQ` change notification to the a2bus (`a2bus.cpp/.h`, `bus_irq_w()`)
- `mame/patches/mame-apple2e-backspace.patch`: fixes Apple IIe Backspace input
- `mame/roms/a2cpmcard.zip`: the U26 PROM dump (`r29623.u26`, 512 bytes, CRC32 `7b010a70`), which the card loads
- `mame/screenshots/cpm-card-boot.png`: the card running in MAME

**AppleWin (`applewin/`)**

- `applewin/applewin-cpmcard.patch`: the whole change, for `git am`
- `applewin/source/ALSCPMCard.cpp` and `ALSCPMCard.h`: the card sources (a copy of what the patch adds)
- `applewin/screenshots/cpm-card-boot.png`: the card running in AppleWin

## MAME

### Apply the patches and build MAME

These changes are based on MAME commit `84981cc15cfc1429e48f098d80c6dd97bc82a0bc`. Clone MAME and this repository into sibling directories, then apply both patches from the MAME checkout:

```bash
git clone https://github.com/mamedev/mame.git
git clone https://github.com/mildstorm/TheCPMCard.git
cd mame
git checkout 84981cc15cfc1429e48f098d80c6dd97bc82a0bc
git apply ../TheCPMCard/mame/patches/mame-cpmcard.patch
git apply ../TheCPMCard/mame/patches/mame-apple2e-backspace.patch
cp ../TheCPMCard/mame/roms/a2cpmcard.zip roms/
```

The card does not start without `roms/a2cpmcard.zip`. The Backspace patch maps the Apple IIe Delete key, which is bound to the host Backspace key, to ASCII Backspace (`0x08`) so CP/M command-line editing works as expected.

Build the Apple IIe target from the MAME source directory:

```bash
make -j$(nproc) SUBTARGET=apple2e SOURCES=src/mame/apple/apple2e.cpp REGENIE=1
```

See the [MAME compilation guide](https://docs.mamedev.org/initialsetup/compilingmame.html) for platform-specific prerequisites and build instructions.

### Run CP/M in MAME

Install the ALS CP/M card in any free slot and a 5.25-inch Disk II controller in slot 6. The boot code finds the card's slot itself; booting was verified with the card in slots 1, 4, 5 and 7. **Do not fit a Microsoft Z-80 SoftCard at the same time** (see "Shared material > Boot process" below). The command below keeps the default slot 6 Disk II controller, puts the CP/M card in slot 4, and mounts the CP/M Plus system disk and GSX-80 D1 disk in the first two drives.

Run it from the MAME source directory. This example assumes the MAME and TheCPMCard repositories are sibling directories:

```bash
./apple2e.exe apple2e -window -nomaximize -sl4 alscpmcard \
  -flop1 "../TheCPMCard/CPM/CPM.Disk1.DSK" \
  -flop2 "../TheCPMCard/CPM/GSX-80 VERSION 1.1/GSX80D1.DSK"
```

MAME defaults to full-screen mode. `-window -nomaximize` opens it in a smaller window; drag a window edge to resize it.

At the startup menu, press `4` to reach the `A>` prompt. Pressing the host Backspace key removes the previous character.

The image below shows the complete CP/M Plus 3.01C startup menu:

![ALS The CP/M Card running in MAME](mame/screenshots/cpm-card-boot.png)

GSX-80 1.1 (`B:ALSDEMO`, output device `1` - CRT) draws its demo when CP/M is booted from `CPM/CPMPlus-CPM PLUS REV 301B2/Rev301B2D1.DSK`. Booted from 3.01C (`CPM.Disk1.DSK`), the screen switches to hi-res but stays blank: the DDAPPLE driver clears the screen through a 6502 routine at `$03E0` that the 3.01C 6502 BIOS does not install (all `00`).

## AppleWin

### Apply to AppleWin and build

Based on AppleWin commit `7fd7fd7c` (upstream master). The same change is submitted to AppleWin as [PR #1542](https://github.com/AppleWin/AppleWin/pull/1542). The patch carries the new `source/ALSCPMCard.{h,cpp}` and the card registration, command line, VS project and help changes. `applewin/source/` holds a copy of the same card sources.

```bash
git clone https://github.com/AppleWin/AppleWin.git
cd AppleWin
git checkout 7fd7fd7c
git am ../TheCPMCard/applewin/applewin-cpmcard.patch
```

Build `AppleWin-VS2026.vcxproj` as Release/Win32 with Visual Studio 2026. Without the VS2022 build tools (v143), override the toolset so the library sub-projects build too:

```bash
MSBuild AppleWin-VS2026.vcxproj /p:Configuration=Release /p:Platform=Win32 /p:PlatformToolset=v145
```

### Run CP/M in AppleWin

Choose "ALS CP/M Card" in a slot in the configuration dialog, or use the command line. At the startup menu press `4` for the `A>` prompt.

```bash
Release\AppleWin.exe -s5 alscpmcard -d1 "..\TheCPMCard\CPM\CPM.Disk1.DSK"
```

- It cannot be fitted together with a Microsoft Z-80 SoftCard (`-sN softcard`): one Z80 card at a time.
- Implementation: AppleWin's single Z80 (the VICE core) gains a board hook (`Z80Board`). Through it the card supplies the memory, I/O, the clock (6 MHz in bank 1 with the M1 stretch, 3 MHz in bank 0) and a level `/INT` (IM 0/1/2). Without a board the SoftCard behaves as before.
- AppleWin runs one CPU at a time, so the Z80 does not run on from its own RAM while the 6502 has the bus. CP/M Plus 3.01C always hands the bus over from Apple memory, so the result is the same.
- The U26 table is the upper 256 bytes of the dumped PROM, built into the source (`kU26`).
- Verified: CP/M Plus 3.01C boots, and `DIR` and `DATE` (running clock) work; the GSX-80 demo (`ALSDEMO`) draws when booted from 3.01B2. Microsoft CP/M 2.20B on the SoftCard is unchanged.

The image below shows AppleWin after typing `4` and `DIR`:

![ALS The CP/M Card running in AppleWin](applewin/screenshots/cpm-card-boot.png)

`CPM/GSX-80 VERSION 1.1/GSX80D1-ROSE.DSK` is a copy of GSX80D1 with three added GSX-80 sample programs. Boot 3.01B2 and run them from drive B.

| Program | Screen |
|---|---|
| `GSXROSE` | Return steps through: [circular web](applewin/screenshots/gsx-rose.png), [Lissajous lines](applewin/screenshots/gsx-lissa.png), [string art](applewin/screenshots/gsx-strings.png), [axes](applewin/screenshots/gsx-axes.png), [bar chart](applewin/screenshots/gsx-chart.png) |
| `GSXCHART` | [Chart modelled on a DR Graph screen](applewin/screenshots/gsx-drgraph-style.png) |
| `GSXDRAW` | [Picture modelled on a DR Draw screen](applewin/screenshots/gsx-drdraw-style.png) |

The source and build steps are in [samples](<CPM/GSX-80 VERSION 1.1/samples/README.md>). The original disk's `ALSDEMO` looks like [this](applewin/screenshots/gsx-alsdemo.png).

`GSX80D1-DHGR.DSK` shows the same programs at 560x192 (double hi-res). It needs a 128K Apple //e and has only been tested in emulators. See [dhgr](<CPM/GSX-80 VERSION 1.1/dhgr/README.md>) (Korean). The screens below are from AppleWin.

| | |
|:---:|:---:|
| <a href="applewin/screenshots/gsx-dhgr-rose.png"><img src="applewin/screenshots/gsx-dhgr-rose.png" alt="Circular web (GSXROSE), 560x192" width="400"></a><br>Circular web (`GSXROSE`) | <a href="applewin/screenshots/gsx-dhgr-lissa.png"><img src="applewin/screenshots/gsx-dhgr-lissa.png" alt="Lissajous lines (GSXROSE), 560x192" width="400"></a><br>Lissajous lines (`GSXROSE`) |
| <a href="applewin/screenshots/gsx-dhgr-strings.png"><img src="applewin/screenshots/gsx-dhgr-strings.png" alt="String art (GSXROSE), 560x192" width="400"></a><br>String art (`GSXROSE`) | <a href="applewin/screenshots/gsx-dhgr-chart.png"><img src="applewin/screenshots/gsx-dhgr-chart.png" alt="Bar chart (GSXROSE), 560x192" width="400"></a><br>Bar chart (`GSXROSE`) |
| <a href="applewin/screenshots/gsx-dhgr-drgraph-style.png"><img src="applewin/screenshots/gsx-dhgr-drgraph-style.png" alt="DR Graph screen (GSXCHART), 560x192" width="400"></a><br>DR Graph screen (`GSXCHART`) | <a href="applewin/screenshots/gsx-dhgr-drdraw-style.png"><img src="applewin/screenshots/gsx-dhgr-drdraw-style.png" alt="DR Draw screen (GSXDRAW), 560x192" width="400"></a><br>DR Draw screen (`GSXDRAW`) |

## Shared material

The hardware description both ports follow, and the disks (`CPM/`) and photos (`photos/`) they share.

### Hardware model

The emulation follows photos of a real board (PCB "DIGITAL RESEARCH / Advanced Logic Systems", 08-83) and `CPM/CPM Card Schematic.pdf` (rev A, 05-04-83).

| Part | Function |
|------|----------|
| U15 Z0840006PSC | Z80B, 12 MHz crystal (Y1) / 2 = 6 MHz |
| U2-U5, U7-U10 M5K4164S-15 | 8 × 64K×1 DRAM = 64K card RAM |
| U26 Raytheon R29623 (20-pin bipolar PROM) | Z80 → Apple address translation, one entry per 256-byte page |
| U22 74S113 | 6502/Z80 bus ownership toggle + Z80 clock divider |
| U6 74LS74 | M1 clock stretch (DRAM timing) |
| U27 74LS74 | Bank latch + 62 Hz tick flip-flop |
| U1 4020 | Apple Φ1 / 2^14 ≈ 62 Hz real-time-clock tick |

Component side: [photos/Scan_20261112_233251.jpg](photos/Scan_20261112_233251.jpg), solder side: [photos/Scan_20261112_233343.jpg](photos/Scan_20261112_233343.jpg)

The card has **no firmware ROM**; everything is loaded from disk by the 6502. The only programmable part is the U26 PROM. It was dumped on 2026-12-11 with [ROMReader](https://github.com/mildstorm/ROMReader) (15 reads, all identical; `mame/roms/a2cpmcard.zip`). Where it sits on the card: [photos/u26_location.jpg](photos/u26_location.jpg).

- **Hand-off**: every write to `$Cnxx` (from the 6502, or from the Z80 through DMA) toggles bus ownership, and the card asserts /DMA while the Z80 owns the bus. The Z80 is never stopped as a whole: /WAIT is asserted only when it accesses Apple memory while the 6502 owns the bus, so it can keep running from card DRAM in parallel with the 6502 (emulated with MAME's restartable memory access). Reads of `$Cnxx` are not decoded (open bus).
- **Bank latch (U27)**: D0 is latched on every Z80 I/O write; the port address is not decoded. The CP/M 3 BIOS writes `F0` (bank 0) / `FF` (bank 1) to port 00. Z80 I/O reads return D0 = Apple /IRQ, D1-D7 = 1.
- **Memory map**: in bank 0 (reset state) Z80 `$0000-$EFFF` goes to Apple memory through U26. The PROM sees Z80 A15 inverted, and its pin 19 (A8) is tied high, so only its upper 256 bytes are used (the lower half is an identity table). The dumped table: Z80 `$0000-$2FFF` → `$9000-$BFFF`, `$3000-$5FFF` → `$D000-$FFFF`, `$6000` → `$C000` I/O, `$7000-$EFFF` → `$0000-$7FFF`, the same 4K remap as the Microsoft SoftCard. Before the dump the emulation used a table guessed from the 3.01C software with `$3000` → `$F000` and `$4000-$5FFF` → `$D000-$EFFF`; the other 208 of 256 entries matched. In bank 1, `$0000-$EFFF` is card DRAM. `$F000-$FFFF` is card DRAM in both banks.
- **Real-time clock**: U1 divides Apple Φ1 by 2^14 (≈62.3 Hz). Z80 /INT = tick pending OR Apple /IRQ (slot pin 30). Interrupt acknowledge clears the tick and puts `$F7` (`RST 30h` in IM 0) on the bus. The 3.01C BIOS clock handler at `$FB94` counts 60 ticks per second, so `DATE` shows a running clock that is about 4% fast, as on the real card.
- **Z80 clock**: in bank 1 U6 removes one 12 MHz pulse per opcode fetch (M1 = 4.5 T-states, emulated as one extra T-state every second fetch). In bank 0 the divider only runs while Apple Φ0 is high, which is exactly 50% of every Apple cycle, so the Z80 averages 3 MHz (0.5 clock scale; the two crystals are not phase-locked).

### Boot process

Found by disassembling the CP/M Plus 3.01C boot disk (`CPM.Disk1.DSK`). Another emulator has to reproduce this sequence.

1. The Disk II boot ROM reads the loader on track 0 into `$0800`. `$08FE` = `$00` (found flag) and `$08FF` = `$C7` (slot under test).
2. The loader (`$092A`) writes `STA $Cn00` for slots 7 down to 1 and checks `$08FE` after each. It decrements the `$Cn00` operand and `$08FF` together. With no ROM, this write is the only way to find the card.
3. The card that receives the write takes the bus, and its Z80 runs from `$0000` (Apple `$9000`), straight out of reset:
   - It reads Z80 `$5000` (Apple `$F000`, language card area), inverts the byte, writes it back and compares. It only continues if language card RAM could not be written.
   - It reads its slot from `$08FF`, stores it at `$03CA`, and sets `$08FE` = `$FF` to report that it was found.
   - It writes `$Cn00` to give the bus back to the 6502.
4. The 6502 sees `$08FE` ≠ 0, jumps to `$0970` and loads CP/M.

What follows from this:

- **No SoftCard alongside**: Microsoft CP/M finds its SoftCard the same way (a write to each slot's `$Cn00`), so each CP/M wakes the other card. With both cards fitted in MAME, Microsoft CP/M hangs.
- **The Z80 must start at `$0000`**: a Z80 that leaves reset anywhere else (for example taking a stale pending NMI to `$0066`) skips step 3. It then hands the bus to the default slot 4 (`$C400`) and hangs. MAME's Z80 clears a pending NMI on reset, so this cannot happen here. When porting to another Z80 core, check that its reset clears a pending NMI.
- **The 6502 must stop right after its `$Cn00` write**: one more instruction decrements `$08FF`, and the Z80 hands the bus to the wrong slot.

### Disk images and reference documents

The `CPM/` directory includes CP/M 2.2 and CP/M Plus disks, a ProDOS disk, and reference PDFs for the card. Some disk images and documents may be third-party works; check the applicable rights and licenses before using or distributing them.
