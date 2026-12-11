# Daisy Seed2 DFM carrier — v3.4

A carrier for the Electrosmith Daisy Seed2 DFM that breaks every module pin out to labelled female sockets, adds line-level audio jacks and keeps the differential outputs on a screw terminal.

115 × 72 mm, 2 layers, fully routed. KiCad 10 DRC: 0 errors, 0 unconnected, 0 schematic-parity issues.

The 6 remaining DRC warnings are all "silkscreen clipped by board edge". They come from the four edge connectors (two jacks, two screw terminals), whose bodies overhang the edge on purpose. The module now sits 1 mm inside the right edge and has a courtyard, so DRC checks it too.

![top](preview_top.png)

## What changed from v3.3 (issue #2, "DFM Carrier Rework List")

| Rework item | v3.4 |
|---|---|
| Make the adapted pin banks more organized / intuitive / ergonomic | Sockets regrouped by peripheral: **J3** BUS (SPI1 · I2C1 · UART1), **J4** SAI2, **J5** SD card, **J7** USB, **J2** ANALOG. Every socket starts **3V3, GND** (pins 1, 2) and ends **GND, 3V3** (last two pins), so a plug turned 180° still lands 3V3 on 3V3 and GND on GND. Signals run in Daisy order (A0, A1, A2 …). Every pin is labelled on the front silk; the back silk has full tables with the Daisy pin names. |
| Eliminate one of the two I2C connectors | One STEMMA QT / Qwiic port (**J15**). |
| Line in / out on the same end, with the differential IO moved there | Left end: **J8 LINE IN**, **J9 LINE OUT** (3.5 mm TRS), and **J13 DIFF OUT** (screw terminal). |
| Digital and analog IO on opposite sides, power distributed to both | **Top edge = digital (3V3_D)**, **bottom edge = analog (3V3_A)**. Each side gets its own rail on pins 1/2 and the last pin pair. GND on both sides. USB is on the right end. |
| Better diagram of how the DFM pinout is adapted | The schematic's left half is a **DFM → carrier adapter map** (top view, same layout as the board). Each DFM pad lists the socket pin it lands on. Each socket pin lists the DFM pad behind it. Cells are colour-coded by signal type. |
| Note the function of the DNP resistors | R40/R41 (I²C pull-ups) and R11/R12 (line-in pad) are explained on the schematic (DNP PARTS block), on the back silk and in this README. See [DNP parts](#dnp-parts). |
| Female headers instead of ribbon connectors | All IDC box headers replaced by 2-row 2.54 mm female sockets (`PinSocket_2xNN_P2.54mm_Vertical`). |

Wiring changes to check before you reuse old cables:

- **The ribbon pinouts are gone.** Every socket has a new pinout; see the tables below.
- **The raw audio ribbon (old J1) is gone.**
  - The audio inputs now arrive through J8.
  - The differential outputs are on J13 and also feed J9.
  - AUDIO_VCOM is left unconnected.
- **J13 order is unchanged: R− R+ L+ L−** (top to bottom). With this order both pairs reach J13 from bank D without crossing. Each leg now has a 100 Ω series resistor (R7–R10).
- **Power moved off the sockets.** VIN now goes into its own screw terminal, **J1**. J6 carries only 3V3_D, 3V3_A and GND.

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
 │                     J2 ANALOG                  J6 3V3  J1 VIN  D1  C1        │
 └──────────────────────────── ANALOG I/O · 3V3_A ──────────────────────────────┘
```

## Socket pinouts

All sockets are 2-row, 2.54 mm. Pin 1 is at the left (marked "1"); odd pins are on the upper row.

The sockets aren't keyed, so each pinout is mirrored at the ends: pin 1 = 3V3, pin 2 = GND, second-to-last = GND, last = 3V3. A plug turned 180° puts signals on the wrong pins but never 3V3 on GND. `design_v9.py` checks this for every socket.

### J3 — BUS (2x6, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D8 SPI1 SCK | 4 | D7 SPI1 CS |
| 5 | D10 SPI1 MOSI | 6 | D9 SPI1 MISO |
| 7 | D11 I2C1 SCL | 8 | D12 I2C1 SDA |
| 9 | D13 UART1 TX | 10 | D14 UART1 RX |
| 11 | GND | 12 | 3V3_D |

### J4 — SAI2 (2x5, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D24 SAI2 MCLK | 4 | D28 SAI2 SCK |
| 5 | D27 SAI2 FS | 6 | D26 SAI2 SDA |
| 7 | D25 SAI2 SDB | 8 | GND |
| 9 | GND | 10 | 3V3_D |

### J5 — SD CARD (2x5, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D6 SD CK | 4 | D5 SD CMD |
| 5 | D4 SD D0 | 6 | D3 SD D1 |
| 7 | D2 SD D2 | 8 | D1 SD D3 |
| 9 | GND | 10 | 3V3_D |

The datasheet calls for 47k pull-ups on CMD and D0–D3 when you wire a bare microSD socket. Most SD breakouts already have them.

### J7 — USB (2x4, top edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | D0 USB ID | 4 | GND |
| 5 | D30 USB D+ | 6 | D29 USB D− |
| 7 | GND | 8 | 3V3_D |

D+/D− run as a coupled pair (0.25 mm traces, 0.5 mm pitch) from bank B up under the module. This is the STM32's OTG_HS peripheral on its internal full-speed PHY (12 Mbit/s), so short jumper leads work. There is no 5 V (VBUS) pin: a USB device plugged in here needs its own supply.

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
| 15 | GND | 16 | 3V3_A |

⚠ = 3.3 V-only (not 5 V tolerant), per the DFM datasheet; marked with * on the front silk. Every other GPIO is 5 V tolerant.

A pot wires straight across one end: 3V3_A, wiper → An, GND.

### J6 — 3V3 OUT (2x3, bottom edge)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3V3_D | 2 | GND |
| 3 | GND | 4 | GND |
| 5 | GND | 6 | 3V3_A |

Outputs only. Turned 180°, 3V3_D and 3V3_A swap, which is harmless: both are 3.3 V.

### J1 — VIN (2-pos screw terminal, bottom edge)

| Pin | Signal |
|---|---|
| 1 (+) | VIN_IN, 9 V or 12 V DC |
| 2 | GND |

### Audio end (left edge)

| Ref | Part | Pins |
|---|---|---|
| J8 | LINE IN, 3.5 mm TRS (CUI SJ1-3533NG) | T = L, R = R, S = GND → ESD (D2) → 1k (R1/R2) → DFM D1/D2 |
| J9 | LINE OUT, 3.5 mm TRS (CUI SJ1-3533NG) | T = L, R = R, S = GND |
| J13 | DIFF OUT, 4-pos 3.5 mm screw terminal (Phoenix PT 1,5/4-3,5-H) | top to bottom R− R+ L+ L− (DFM D7 D6 D5 D4), 100 Ω (R7–R10) in every leg |
| J15 | STEMMA QT / Qwiic (JST SH 4-pin) | GND, 3V3_D, SDA = D12, SCL = D11 |

- **Line in:** the DFM's audio inputs are AC-coupled on the module (datasheet Table 1). Max 1 Vrms / 3.6 Vpp.
  - D2 (PESD5V0S2BT, bidirectional) clamps ESD at the jack; R1/R2 are 1k series protection.
  - Consumer gear (−10 dBV) and synths fit as-is. For pro +4 dBu sources, fit R11/R12 (1k) for a −6 dB pad.
- **Line out:** taps the **+ leg** of each differential output.
  - The path is 10 µF (blocks the ~2.5 V bias) → 1k build-out → jack, with a 100k bleed that holds the jack at 0 V DC.
  - Level is 1 Vrms at 0 dBFS, single-ended (half the differential swing); −0.8 dB into a 10k line input.
  - The 1k means a mono (TS) plug, which shorts the ring, or a pair of headphones can't drag down the + leg that J13 shares.
  - It drives line inputs, headphone amps and mixers. It is not a headphone output.
- **Diff out:** the DFM's differential line outputs (≈1 Vrms per leg, ~2.5 V DC bias) through 100 Ω per leg, for class-D amps with A+/A− inputs. The amps need their own supply.

## DNP parts

| Ref | Value | What it adds when fitted |
|---|---|---|
| R40 | 4.7k 0805 | SDA pull-up to 3V3_D for the Qwiic/I2C bus. |
| R41 | 4.7k 0805 | SCL pull-up to 3V3_D. Fit together with R40. |
| R11 | 1k 0805 | LINE IN L shunt to GND after R1: a −6 dB pad for +4 dBu sources. |
| R12 | 1k 0805 | LINE IN R shunt. Fit together with R11. |

- **Leave R40/R41 empty** for Adafruit STEMMA QT and SparkFun Qwiic boards, which carry their own pull-ups.
- **Fit both** for bare sensors or any I2C device without pull-ups (I2C does not work without them).
- The pull-ups also serve I2C wired through J3 pins 7/8, because that is the same bus.

## Routing notes

- **Audio outputs are hand-routed and locked** as tight pairs: 0.25 mm traces at 0.5 mm pitch inside a pair, 1.0 mm between the R and L pairs.
  - Top layer: DFM bank D → west → down a dedicated corridor → R7–R10 → J13.
  - No vias, and nothing else runs on the top layer inside the corridor.
- **Line in is hand-routed and locked** too: bank D → north of the bank → west along its own top-layer strip to R1/R2, 1.0 mm apart. Keep-outs on both layers hold digital nets at least 1.8 mm away; they cross it on the bottom layer only near the bank.
- **Line-out feeds** leave the bottom side of the DFM's D5/D6 through-hole pads. They cross under the corridor at right angles, then one via each takes them up to C2/C3.
- **Analog inputs** (A0–A13, DACs, line in), the audio outputs and the line-out nets are routed with 0.5 mm clearance to other nets.
- **Power:** VIN at 0.6 mm, 3V3_D / 3V3_A at 0.4 mm.
- **Ground:** pours on both layers, tied together by ~280 GND stitching vias on a 4 mm grid.

See `net_report.csv` for per-net lengths, widths and via counts.

## Power

- Feed 9 V or 12 V DC into J1 (+ on pin 1). The module accepts 6.1–15 V, but 9 or 12 V keeps the codec running and leaves margin below its 15 V maximum. The path is SS34 (D1) → DFM VIN, with a 47 µF electrolytic (C1) to damp hot-plug ringing. D1 also blocks a reversed supply.
- The codec needs VIN ≥ 6.1 V. USB alone runs the MCU, sensors and sockets only.

## BOM (27 fitted parts + 4 DNP)

| Qty | Part | Refs |
|---|---|---|
| 1 | Daisy Seed2 DFM + 5× Amphenol 20021311-00010T4LF sockets | U1 |
| 1 | 2x8 female socket, 2.54 mm | J2 |
| 1 | 2x6 female socket, 2.54 mm | J3 |
| 2 | 2x5 female socket, 2.54 mm | J4, J5 |
| 1 | 2x4 female socket, 2.54 mm | J7 |
| 1 | 2x3 female socket, 2.54 mm | J6 |
| 1 | 2-pos 3.5 mm screw terminal, Phoenix PT 1,5/2-3,5-H | J1 |
| 2 | 3.5 mm TRS jack, CUI SJ1-3533NG | J8, J9 |
| 1 | 4-pos 3.5 mm screw terminal, Phoenix PT 1,5/4-3,5-H | J13 |
| 1 | JST SM04B-SRSS-TB (STEMMA QT / Qwiic) | J15 |
| 1 | SS34 Schottky (SMA) | D1 |
| 1 | PESD5V0S2BT dual bidirectional ESD diode (SOT-23) | D2 |
| 1 | 47 µF 25 V SMD electrolytic, 6.3 × 7.7 mm | C1 |
| 2 | 10 µF 25 V X7R 1206 | C2, C3 |
| 4 | 1k 0805 | R1, R2, R3, R5 |
| 4 | 100 Ω 0805 | R7, R8, R9, R10 |
| 2 | 100k 0805 | R4, R6 |
| 0 | 1k 0805, DNP (optional line-in pad) | R11, R12 |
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
| 1 | `design_v9.py` | Nets, socket pinouts and parts, plus consistency checks (pin 1 = 3V3, pin 2 = GND, 180°-reversal safety, analog/digital split). |
| 2 | `gen_sch_v9.py` | Schematic (KiCad 10 format) with the adapter map. |
| 3 | `gen_pcb_v9.py` | Placement, outline, front/back silk and pours. |
| 4 | `preroute_v9.py` | Locked audio pairs, line-out feeds and the USB pair, plus the router keep-outs. |
| 5 | `route_v9.py` | Freerouting 2.6 CLI with net classes; re-locks the hand routes after import. |
| 6 | `stitch_v9.py` | GND stitching vias. |
| 7 | (build script) | ERC, DRC, schematic PDF, `net_report_v9.py`, 3D previews. |

The build writes into `build/`. Copy the `.kicad_sch`, `.kicad_pcb`, PDF, previews and `net_report.csv` back to the repo root.
