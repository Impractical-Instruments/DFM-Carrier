# Daisy Seed2 DFM carrier — v3.3

v3.2 with the signal-integrity fixes. The parts and the ribbon pinouts are the same. Only the copper and the J13 pin order changed.

114 × 92 mm, 2 layers, fully routed. KiCad DRC: 0 errors, 0 unconnected.

> **J13 order changed:** left → right it is now **R−  R+  L+  L−** (the silkscreen matches).
> With this order both pairs reach J13 without crossing, so they stay side by side the whole way with no vias.
> Wire your amps by the labels.

## What changed from v3.2

- **Audio outputs are hand-routed as tightly coupled pairs.** Each pair uses 0.25 mm traces 0.5 mm apart, locked in KiCad.
  - Top layer: DFM bank D → east → south → J13.
  - Bottom layer: J13 → along the bottom edge → J1.
  - About 85 % of each pair runs side by side. The rest is pad fan-out.
- **Quiet zone around the audio.**
  - Nothing else may run on the same layer within 0.5 mm of an audio trace.
  - Two strips are kept clear of all other copper: the strip along the bottom edge (both layers), and a corridor around the top-layer audio band.
  - Result: no SD, USB or SPI line runs alongside an audio output any more.
- **3V3_A re-routed.** It no longer runs beside SPI1 SCK (70 mm before) or UART TX (10 mm before). It now meets digital lines only at right-angle crossings.
- **USB D+/D− hand-routed as a coupled pair** (~90 % coupled).
- **Analog inputs get extra spacing.** The analog pins (A0–A13), AUDIO_IN L/R and VCOM keep 0.35 mm from other signals. The audio inputs and VCOM run as one bundle on the bottom layer.
- **Ground.**
  - About 330 GND stitching vias on a 4 mm grid tie the top and bottom pours together.
  - Any via that wouldn't land in ground copper on both layers was removed.
  - The pour over and under the audio runs is solid except where other traces cross at right angles.

## Before / after (same analysis script on both boards)

| Check | v3.2 | v3.3 |
|---|---|---|
| L pair, length run side by side | 31 % | 88 / 82 % |
| R pair, length run side by side | 0 % (L and R on different layers) | 84 / 89 % |
| USB pair, length run side by side | 80 % | 89 / 91 % |
| Digital lines running alongside an audio output, same layer, ≤1 mm gap | USB D+ 13 mm, SD_CK 15 mm, SD_CMD 12 mm | SD_CK 1.1 mm (pad fan-out only) |
| 3V3_A running alongside a digital line | SPI SCK 70 mm, UART TX 10 mm | SPI SCK 1.5 mm (crossing) |
| Ground plane under the audio outputs | 69–86 % | 82–84 % |
| GND stitching vias | 0 | 335 |

L+ now runs next to R+ for ~140 mm, 0.75 mm apart. That is roughly 3 pF of mutual capacitance. Driven from the codec's low-impedance outputs, it works out to well under −90 dB of crosstalk at 20 kHz. That is below the codec's own channel separation.

## What's on it

- **Ribbons J1–J6**: all 50 DFM pins on keyed IDC box headers, conductor N = pin N. J3 pin 14 is GND; there is no +5V rail.
- **2 sensor ports J15/J16**: STEMMA QT / Qwiic JST-SH (GND, 3V3, SDA = D12, SCL = D11).
  - Pull-up pads R40/R41 are DNP, because Adafruit STEMMA QT boards have their own pull-ups.
  - Fit 4.7k 0805 resistors for sensors without pull-ups.
- **AUDIO OUT J13**: 4-pos 3.5 mm screw terminal, **R− R+ L+ L−**.
  - These are the DFM's differential line outputs: ≈1 V rms full scale, ~2.5 V DC bias.
  - Connect them to outboard class-D amps with differential inputs (A+ / A−). The speakers go on the amps.
- **Power in: J6 pin 1**, 7–15 V, GND on pins 2/4/6.
  - The path is SS34 → DFM VIN, with a 47 µF electrolytic (C1) to damp hot-plug ringing over the ribbon.
  - The codec needs this supply (VIN ≥ ~6.5 V). USB alone runs the MCU, sensors and ribbons.
  - Outboard amps need their own supply.

## In KiCad 9
1. Open `DFM_Carrier_v3_3.kicad_pro` and accept the upgrade.
2. In the PCB editor, right-click U1 → Update Footprint.
3. Press **B** to refill the pours, then run DRC.

The hand-routed audio, USB, 3V3_A and audio-input traces are **locked**. To edit them, select them and press L to unlock.

## BOM (16 fitted parts + 2 DNP)
| Qty | Part | Refs |
|---|---|---|
| 1 | Daisy Seed2 DFM + 5× Amphenol 20021311-00010T4LF | U1 |
| 1 | 2x5 IDC box header | J1 |
| 3 | 2x8 IDC box header | J2, J3, J5 |
| 1 | 2x7 IDC box header | J4 |
| 1 | 2x3 IDC box header | J6 |
| 1 | 4-pos 3.5 mm screw terminal (Phoenix PT 1,5/4-3,5-H) | J13 |
| 2 | JST SM04B-SRSS-TB (STEMMA QT) | J15, J16 |
| 1 | SS34 Schottky (SMA) | D1 |
| 1 | 47 µF 25 V SMD electrolytic, 6.3 × 7.7 mm | C1 |
| 0 | 4.7 kΩ 0805 — DNP (optional I²C pull-ups) | R40, R41 |
| 4 | M3 mounting holes | H1–H4 |

## Ribbon pinouts (unchanged from v3.2)

### J1 — AUDIO (2x5)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | AUDIO_IN_L | 2 | GND |
| 3 | AUDIO_IN_R | 4 | GND |
| 5 | AUDIO_OUT_L+ | 6 | AUDIO_OUT_L- |
| 7 | GND | 8 | AUDIO_OUT_R+ |
| 9 | AUDIO_OUT_R- | 10 | AUDIO_VCOM |

### J2 — CONTROLS (2x8)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_A | 2 | GND |
| 3 | D15_A0 | 4 | D16_A1 |
| 5 | D17_A2 | 6 | D18_A3 |
| 7 | D19_A4 | 8 | D20_A5 |
| 9 | D21_A6 | 10 | D22_A7_DAC2 |
| 11 | D23_A8_DAC1 | 12 | D31_A12 |
| 13 | D32_A13 | 14 | GND |
| 15 | 3V3_A | 16 | GND |

### J3 — BUS (2x8)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D8_SPI1_SCK | 4 | GND |
| 5 | D10_SPI1_MOSI | 6 | D9_SPI1_MISO |
| 7 | D7_SPI1_CS | 8 | GND |
| 9 | D11_I2C1_SCL | 10 | D12_I2C1_SDA |
| 11 | D13_UART1_TX | 12 | D14_UART1_RX |
| 13 | GND | 14 | GND |
| 15 | 3V3_D | 16 | GND |

### J4 — SAI2/GPIO (2x7)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D24_SAI2_MCLK | 4 | GND |
| 5 | D28_SAI2_SCK | 6 | GND |
| 7 | D27_SAI2_FS | 8 | D25_SAI2_SDB |
| 9 | D26_SAI2_SDA | 10 | GND |
| 11 | D0_USB_ID | 12 | GND |
| 13 | 3V3_D | 14 | GND |

### J5 — SD/USB (2x8)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D6_SD_CK | 4 | GND |
| 5 | D5_SD_CMD | 6 | D4_SD_D0 |
| 7 | D3_SD_D1 | 8 | GND |
| 9 | D2_SD_D2 | 10 | D1_SD_D3 |
| 11 | GND | 12 | D30_USB_DP |
| 13 | D29_USB_DM | 14 | GND |
| 15 | 3V3_D | 16 | GND |

### J6 — POWER (2x3)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VIN_IN | 2 | GND |
| 3 | 3V3_D | 4 | GND |
| 5 | 3V3_A | 6 | GND |

## How the board was routed (scripts/)

1. `gen_sch_v8.py`, `gen_pcb_v8.py`: generate the schematic and the placed board from `design_v8.py`.
2. `preroute_v8.py`: hand-defined, locked routes for the audio pairs, 3V3_A and the USB pair.
3. `lock_from.py`: locks the audio-input/VCOM bundle.
4. `postdsn.py`: sets the Freerouting net classes (audio 0.5 mm, analog 0.35 mm) and the keep-out strips.
5. Freerouting 1.9 routes the rest.
6. `import_ses2.py`: imports the routing back into the board.
7. `stitch.py`: adds the GND stitching vias.
8. `drc.py` / `analyze2.py`: DRC and the coupling/proximity/ground analysis behind the table above.
