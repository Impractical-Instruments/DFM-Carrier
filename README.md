# Daisy Seed2 DFM carrier — v3.4

A carrier for the Electrosmith Daisy Seed2 DFM that breaks every module pin out to labelled female sockets, adds line-level audio jacks and keeps the differential outputs on a screw terminal.

114 × 72 mm, 2 layers, fully routed. KiCad 10 DRC: 0 errors, 0 unconnected, 0 schematic-parity issues.

The 10 remaining DRC warnings are all "silkscreen clipped by board edge". They come from the module outline and the three edge connectors (jacks, terminal), whose bodies overhang the edge on purpose.

![top](preview_top.png)

## What changed from v3.3 (issue #2, "DFM Carrier Rework List")

| Rework item | v3.4 |
|---|---|
| Make the adapted pin banks more organized / intuitive / ergonomic | Sockets regrouped by peripheral: **J3** BUS (SPI1 · I2C1 · UART1), **J4** SAI2, **J5** SD card, **J7** USB, **J2** ANALOG. On every I/O socket **pin 1 = 3V3 and pin 2 = GND**. Signals run in Daisy order (A0, A1, A2 …). Every pin is labelled on the front silk; the back silk has full tables with the Daisy pin names. |
| Eliminate one of the two I2C connectors | One STEMMA QT / Qwiic port (**J15**). |
| Line in / out on the same end, with the differential IO moved there | Left end: **J8 LINE IN**, **J9 LINE OUT** (3.5 mm TRS), and **J13 DIFF OUT** (screw terminal). |
| Digital and analog IO on opposite sides, power distributed to both | **Top edge = digital (3V3_D)**, **bottom edge = analog (3V3_A)**. Each side gets its own rail on pins 1/2 and the last pin pair. GND on both sides. USB is on the right end. |
| Better diagram of how the DFM pinout is adapted | The schematic's left half is a **DFM → carrier adapter map** (top view, same layout as the board). Each DFM pad lists the socket pin it lands on. Each socket pin lists the DFM pad behind it. Cells are colour-coded by signal type. |
| Note the function of the DNP resistors | R40/R41 are explained on the schematic (DNP PARTS block), on the back silk and in this README. See [DNP parts](#dnp-parts). |
| Female headers instead of ribbon connectors | All IDC box headers replaced by 2-row 2.54 mm female sockets (`PinSocket_2xNN_P2.54mm_Vertical`). |

Wiring changes to check before you reuse old cables:

- **The ribbon pinouts are gone.** Every socket has a new pinout; see the tables below.
- **The raw audio ribbon (old J1) is gone.**
  - The audio inputs now arrive through J8.
  - The differential outputs are on J13 and also feed J9.
  - AUDIO_VCOM is left unconnected.
- **J13 order is unchanged: R− R+ L+ L−** (top to bottom). With this order both pairs reach J13 from bank D without crossing.

## Layout

```
 ┌──────────────────────────── DIGITAL I/O · 3V3_D ─────────────────────────────┐
 │ J15        J3 BUS          J4 SAI2         J5 SD CARD        J7 USB          │
 │ Qwiic      SPI1/I2C1/UART1                                                   │
 │                                   ┌────────────── Daisy Seed2 DFM ───────────┤
 │ J8 LINE IN                        │ bank D                         bank E    │ USB
 │ J9 LINE OUT                       │                                          │ edge
 │ J13 DIFF OUT                      │ bank C                  bank B   bank A  │
 │                                   └──────────────────────────────────────────┤
 │                     J2 ANALOG                  J6 POWER   D1  C1             │
 └──────────────────────────── ANALOG I/O · 3V3_A ──────────────────────────────┘
```

## Socket pinouts

All sockets are 2-row, 2.54 mm. Pin 1 is at the left (marked "1"); odd pins are on the upper row.

### J3 — BUS (2x6, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D8 SPI1 SCK | 4 | D7 SPI1 CS |
| 5 | D10 SPI1 MOSI | 6 | D9 SPI1 MISO |
| 7 | D11 I2C1 SCL | 8 | D12 I2C1 SDA |
| 9 | D13 UART1 TX | 10 | D14 UART1 RX |
| 11 | 3V3_D | 12 | GND |

### J4 — SAI2 (2x5, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D24 SAI2 MCLK | 4 | D28 SAI2 SCK |
| 5 | D27 SAI2 FS | 6 | D26 SAI2 SDA |
| 7 | D25 SAI2 SDB | 8 | GND |
| 9 | 3V3_D | 10 | GND |

### J5 — SD CARD (2x5, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D6 SD CK | 4 | D5 SD CMD |
| 5 | D4 SD D0 | 6 | D3 SD D1 |
| 7 | D2 SD D2 | 8 | D1 SD D3 |
| 9 | 3V3_D | 10 | GND |

The datasheet calls for 47k pull-ups on CMD and D0–D3 when you wire a bare microSD socket. Most SD breakouts already have them.

### J7 — USB HS (2x3, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D0 USB ID | 4 | GND |
| 5 | D30 USB D+ | 6 | D29 USB D− |

D+/D− run as a coupled pair (0.25 mm traces, 0.5 mm pitch) straight up from bank B under the module.

### J2 — ANALOG (2x8, bottom edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_A | 2 | GND |
| 3 | D15 A0 | 4 | D16 A1 |
| 5 | D17 A2 ⚠ | 6 | D18 A3 ⚠ |
| 7 | D19 A4 | 8 | D20 A5 |
| 9 | D21 A6 ⚠ | 10 | D31 A12 |
| 11 | D32 A13 | 12 | GND |
| 13 | D23 A8 / DAC1 ⚠ | 14 | D22 A7 / DAC2 ⚠ |
| 15 | 3V3_A | 16 | GND |

⚠ = 3.3 V-only (not 5 V tolerant), per the DFM datasheet. Every other GPIO is 5 V tolerant.

A pot wires straight across one end: 3V3_A, wiper → An, GND.

### J6 — POWER (2x3, bottom edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VIN_IN (7–15 V) | 2 | GND |
| 3 | 3V3_D | 4 | GND |
| 5 | 3V3_A | 6 | GND |

### Audio end (left edge)

| Ref | Part | Pins |
|---|---|---|
| J8 | LINE IN, 3.5 mm TRS (CUI SJ1-3533NG) | T = L, R = R, S = GND → 1k (R1/R2) → DFM D1/D2 |
| J9 | LINE OUT, 3.5 mm TRS (CUI SJ1-3533NG) | T = L, R = R, S = GND |
| J13 | DIFF OUT, 4-pos 3.5 mm screw terminal (Phoenix PT 1,5/4-3,5-H) | top to bottom R− R+ L+ L− (DFM D7 D6 D5 D4) |
| J15 | STEMMA QT / Qwiic (JST SH 4-pin) | GND, 3V3_D, SDA = D12, SCL = D11 |

- **Line in:** the DFM's audio inputs are AC-coupled on the module (datasheet Table 1). Max 1 Vrms / 3.6 Vpp. R1/R2 are 1k series protection.
- **Line out:** taps the **+ leg** of each differential output.
  - The path is 10 µF (blocks the ~2.5 V bias) → 100 Ω build-out → jack, with a 100k bleed that holds the jack at 0 V DC.
  - Level is 1 Vrms at 0 dBFS, single-ended (half the differential swing).
  - It drives line inputs, headphone amps and mixers. It is not meant to drive headphones directly.
- **Diff out:** the DFM's differential line outputs (≈1 Vrms per leg, ~2.5 V DC bias), for class-D amps with A+/A− inputs. The amps need their own supply.

## DNP parts

| Ref | Value | What it adds when fitted |
|---|---|---|
| R40 | 4.7k 0805 | SDA pull-up to 3V3_D for the Qwiic/I2C bus. |
| R41 | 4.7k 0805 | SCL pull-up to 3V3_D. Fit together with R40. |

- **Leave R40/R41 empty** for Adafruit STEMMA QT and SparkFun Qwiic boards, which carry their own pull-ups.
- **Fit both** for bare sensors or any I2C device without pull-ups (I2C does not work without them).
- The pull-ups also serve I2C wired through J3 pins 7/8, because that is the same bus.

## Routing notes

- **Audio outputs are hand-routed and locked** as tight pairs: 0.25 mm traces at 0.5 mm pitch inside a pair, 1.0 mm between the R and L pairs.
  - Top layer: DFM bank D → west → down a dedicated corridor → J13.
  - No vias, and nothing else runs on the top layer inside the corridor.
- **Line-out feeds** leave the bottom side of the DFM's D5/D6 through-hole pads. They cross under the corridor at right angles, then one via each takes them up to C2/C3.
- **Analog inputs** (A0–A13, DACs, line in) are routed with 0.35 mm clearance to other nets. The audio outputs and line-out nets get 0.5 mm.
- **Power:** VIN at 0.6 mm, 3V3_D / 3V3_A at 0.4 mm.
- **Ground:** pours on both layers, tied together by ~290 GND stitching vias on a 4 mm grid.

See `net_report.csv` for per-net lengths, widths and via counts.

## Power

- Feed 7–15 V into J6 pin 1 (GND on pins 2/4/6). The path is SS34 (D1) → DFM VIN, with a 47 µF electrolytic (C1) to damp hot-plug ringing.
- The codec needs VIN ≥ 6.1 V. USB alone runs the MCU, sensors and sockets only.

## BOM (21 fitted parts + 2 DNP)

| Qty | Part | Refs |
|---|---|---|
| 1 | Daisy Seed2 DFM + 5× Amphenol 20021311-00010T4LF sockets | U1 |
| 1 | 2x8 female socket, 2.54 mm | J2 |
| 1 | 2x6 female socket, 2.54 mm | J3 |
| 2 | 2x5 female socket, 2.54 mm | J4, J5 |
| 2 | 2x3 female socket, 2.54 mm | J6, J7 |
| 2 | 3.5 mm TRS jack, CUI SJ1-3533NG | J8, J9 |
| 1 | 4-pos 3.5 mm screw terminal, Phoenix PT 1,5/4-3,5-H | J13 |
| 1 | JST SM04B-SRSS-TB (STEMMA QT / Qwiic) | J15 |
| 1 | SS34 Schottky (SMA) | D1 |
| 1 | 47 µF 25 V SMD electrolytic, 6.3 × 7.7 mm | C1 |
| 2 | 10 µF 25 V X7R 1206 | C2, C3 |
| 2 | 1k 0805 | R1, R2 |
| 2 | 100 Ω 0805 | R3, R5 |
| 2 | 100k 0805 | R4, R6 |
| 0 | 4.7k 0805, DNP (optional I²C pull-ups) | R40, R41 |
| 4 | M3 mounting holes | H1–H4 |

## Opening in KiCad

Open `DFM_Carrier_v3_4.kicad_pro` in KiCad 10. The Daisy footprint and symbol are in `lib/` and the project lib tables point there.

The hand-routed audio and USB traces are **locked**. To edit them, select them and press L to unlock.

## Regenerating (scripts/)

Everything is generated from `scripts/design_v9.py`, the single source of truth for nets, socket pinouts and parts.

```
"C:\Program Files\KiCad\10.0\bin\python.exe" scripts\build_v9.py build <path-to>\freerouting-cli.exe
```

| Step | Script | Purpose |
|---|---|---|
| 1 | `design_v9.py` | Nets, socket pinouts and parts, plus consistency checks (pin 1 = 3V3, pin 2 = GND, analog/digital split). |
| 2 | `gen_sch_v9.py` | Schematic (KiCad 10 format) with the adapter map. |
| 3 | `gen_pcb_v9.py` | Placement, outline, front/back silk and pours. |
| 4 | `preroute_v9.py` | Locked audio pairs, line-out feeds and the USB pair, plus the router keep-outs. |
| 5 | `route_v9.py` | Freerouting 2.6 CLI with net classes; re-locks the hand routes after import. |
| 6 | `stitch_v9.py` | GND stitching vias. |
| 7 | (build script) | ERC, DRC, schematic PDF, `net_report_v9.py`, 3D previews. |

The build writes into `build/`. Copy the `.kicad_sch`, `.kicad_pcb`, PDF, previews and `net_report.csv` back to the repo root.
