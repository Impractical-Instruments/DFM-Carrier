"""DFM carrier v3.4: single source of truth for the schematic and PCB generators.

Changes from v3.3 (GitHub issue #2, "DFM Carrier Rework List"):
  * IDC ribbon box headers -> 2-row 2.54 mm female sockets, regrouped by peripheral.
    Every socket starts with pin 1 = 3V3, pin 2 = GND and ends with GND, 3V3 (mirrored), so a plug turned
    180 degrees still lands 3V3 on 3V3 and GND on GND. Signals run in numeric order.
  * VIN on its own 2-pin screw terminal (J1); J6 carries only 3V3 and GND.
  * Digital I/O on the top edge (3V3_D), analog I/O on the bottom edge (3V3_A).
  * Audio end (left): stereo LINE IN jack, stereo LINE OUT jack, and the differential AUDIO OUT terminal (J13).
  * One STEMMA QT / Qwiic port instead of two.
"""

PROJECT = "DFM_Carrier_v3_4"
TITLE = "Daisy Seed2 DFM carrier v3.4"
REV = "0.3.4"
DATE = "2026-12-07"

G, V33D, V33A = "GND", "3V3_D", "3V3_A"
BOARD_W, BOARD_H = 115.0, 72.0      # mm; the module's USB end sits 1 mm inside the right edge

# DFM bank pad -> net (pad names match Electrosmith's DAISY_SEED2_DFM(_PTH) footprint)
DFM = {
    # Bank A: power
    "A1": "VIN", "A2": "VIN", "A3": V33D, "A4": V33D, "A5": V33A,
    "A6": G, "A7": G, "A8": G, "A9": G, "A10": G,
    # Bank B: SPI1 / I2C1 / UART1 / USB HS
    "B1": "D9_SPI1_MISO", "B2": "D8_SPI1_SCK", "B3": "D13_UART1_TX", "B4": "D10_SPI1_MOSI",
    "B5": "D14_UART1_RX", "B6": "D7_SPI1_CS", "B7": "D11_I2C1_SCL", "B8": "D12_I2C1_SDA",
    "B9": "D30_USB_DP", "B10": "D29_USB_DM",
    # Bank C: ADC / DAC
    "C1": "D16_A1", "C2": "D19_A4", "C3": "D20_A5", "C4": "D18_A3", "C5": "D17_A2",
    "C6": "D21_A6", "C7": "D15_A0", "C8": "D23_A8_DAC1", "C9": "D22_A7_DAC2", "C10": "D31_A12",
    # Bank D: audio + misc
    "D1": "AUDIO_IN_L", "D2": "AUDIO_IN_R", "D3": "AUDIO_VCOM", "D4": "AUDIO_OUT_L-",
    "D5": "AUDIO_OUT_L+", "D6": "AUDIO_OUT_R+", "D7": "AUDIO_OUT_R-", "D8": "D32_A13",
    "D9": "D0_USB_ID", "D10": "D27_SAI2_FS",
    # Bank E: SAI2 / SDMMC
    "E1": "D24_SAI2_MCLK", "E2": "D25_SAI2_SDB", "E3": "D26_SAI2_SDA", "E4": "D28_SAI2_SCK",
    "E5": "D6_SD_CK", "E6": "D5_SD_CMD", "E7": "D4_SD_D0", "E8": "D3_SD_D1",
    "E9": "D2_SD_D2", "E10": "D1_SD_D3",
}
NC = ["AUDIO_VCOM"]          # left unconnected (no-connect flag on the schematic)

# ---- female socket banks: ref -> (title, side, rows, [pin1..pinN]) ----
# side: "digital" (top edge, 3V3_D) | "analog" (bottom edge, 3V3_A) | "power"
HEADERS = {
    "J3": ("BUS", "digital", 6, [
        V33D, G,
        "D8_SPI1_SCK", "D7_SPI1_CS",
        "D10_SPI1_MOSI", "D9_SPI1_MISO",
        "D11_I2C1_SCL", "D12_I2C1_SDA",
        "D13_UART1_TX", "D14_UART1_RX",
        G, V33D]),
    "J4": ("SAI2", "digital", 5, [
        V33D, G,
        "D24_SAI2_MCLK", "D28_SAI2_SCK",
        "D27_SAI2_FS", "D26_SAI2_SDA",
        "D25_SAI2_SDB", G,
        G, V33D]),
    "J7": ("USB", "digital", 4, [
        V33D, G,
        "D0_USB_ID", G,
        "D30_USB_DP", "D29_USB_DM",
        G, V33D]),
    "J5": ("SD CARD", "digital", 5, [
        V33D, G,
        "D6_SD_CK", "D5_SD_CMD",
        "D4_SD_D0", "D3_SD_D1",
        "D2_SD_D2", "D1_SD_D3",
        G, V33D]),
    "J2": ("ANALOG", "analog", 8, [
        V33A, G,
        "D15_A0", "D16_A1",
        "D17_A2", "D18_A3",
        "D19_A4", "D20_A5",
        "D21_A6", "D31_A12",
        "D32_A13", G,
        "D23_A8_DAC1", "D22_A7_DAC2",
        G, V33A]),
    # 3V3 outputs only (VIN has its own terminal, J1). Turned 180 degrees, 3V3_D and 3V3_A swap: both 3.3 V.
    "J6": ("3V3 OUT", "power", 3, [V33D, G, G, G, G, V33A]),
}

# Front-silk pin labels (short); the back silk carries the full Daisy names.
SHORT = {
    V33D: "3V3", V33A: "3V3A", G: "GND",
    "D8_SPI1_SCK": "SCK", "D7_SPI1_CS": "CS", "D10_SPI1_MOSI": "MOSI", "D9_SPI1_MISO": "MISO",
    "D11_I2C1_SCL": "SCL", "D12_I2C1_SDA": "SDA", "D13_UART1_TX": "TX", "D14_UART1_RX": "RX",
    "D24_SAI2_MCLK": "MCLK", "D28_SAI2_SCK": "SCK", "D27_SAI2_FS": "FS", "D26_SAI2_SDA": "SDA",
    "D25_SAI2_SDB": "SDB", "D0_USB_ID": "ID", "D30_USB_DP": "D+", "D29_USB_DM": "D-",
    "D6_SD_CK": "CK", "D5_SD_CMD": "CMD", "D4_SD_D0": "D0", "D3_SD_D1": "D1", "D2_SD_D2": "D2", "D1_SD_D3": "D3",
    "D15_A0": "A0", "D16_A1": "A1", "D17_A2": "A2", "D18_A3": "A3", "D19_A4": "A4", "D20_A5": "A5",
    "D21_A6": "A6", "D31_A12": "A12", "D32_A13": "A13", "D23_A8_DAC1": "DAC1", "D22_A7_DAC2": "DAC2",
}


def daisy_name(net):
    """'D10_SPI1_MOSI' -> 'D10 MOSI', '3V3_D' -> '3V3_D' (for the back-silk tables)."""
    if net in (G, V33D, V33A):
        return net
    pin = net.split("_")[0]
    return f"{pin} {SHORT[net]}"


THREE_V3_ONLY = ["D17_A2", "D18_A3", "D21_A6", "D22_A7_DAC2", "D23_A8_DAC1"]   # datasheet Table 1

R0805, C1206 = "Resistor_SMD:R_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric"
JACK = "Connector_Audio:Jack_3.5mm_CUI_SJ1-3533NG_Horizontal"

C = {}


def add(ref, sym, value, fp, pins, group, dnp=False, **extra):
    C[ref] = dict(sym=sym, value=value, fp=fp, pins=pins, group=group, dnp=dnp, extra=extra)


def R(ref, a, b, val, grp, dnp=False):
    add(ref, "Device:R", val, R0805, {"1": a, "2": b}, grp, dnp)


# ---------- module ----------
add("U1", "Daisy-Boards:Daisy_Seed2_DFM", "Daisy_Seed2_DFM", "Daisy-Boards:DAISY_SEED2_DFM_PTH",
    {k: v for k, v in DFM.items() if v not in NC}, "module",
    Sockets="5x Amphenol 20021311-00010T4LF (2x5 1.27mm female, THT)")

# ---------- female socket banks ----------
for ref, (name, side, rows, pins) in HEADERS.items():
    add(ref, f"Connector_Generic:Conn_02x{rows:02d}_Odd_Even", f"{name} 2x{rows} socket",
        f"Connector_PinSocket_2.54mm:PinSocket_2x{rows:02d}_P2.54mm_Vertical",
        {str(i + 1): n for i, n in enumerate(pins)}, side)

# ---------- power: J1 screw terminal (9 V or 12 V DC) -> SS34 (reverse-polarity block) -> VIN, 47u bulk ----------
add("J1", "Connector:Screw_Terminal_01x02", "VIN 9V or 12V + -",
    "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal", {"1": "VIN_IN", "2": G}, "power")
add("D1", "Device:D_Schottky", "SS34", "Diode_SMD:D_SMA", {"1": "VIN", "2": "VIN_IN"}, "power")
add("C1", "Device:C_Polarized", "47u 25V electrolytic", "Capacitor_SMD:CP_Elec_6.3x7.7", {"1": "VIN", "2": G}, "power")

# ---------- audio end ----------
# LINE IN: the DFM inputs are AC-coupled on the module (datasheet Table 1), 1 Vrms / 3.6 Vpp max.
add("J8", "Connector_Audio:AudioJack3", "LINE IN (3.5mm TRS)", JACK, {"T": "LINE_IN_L", "R": "LINE_IN_R", "S": G}, "audio")
# D2 clamps ESD at the jack (bidirectional, 5 V standoff: line signals swing both ways around 0 V).
add("D2", "Device:D_TVS_Dual_AAC", "PESD5V0S2BT", "Package_TO_SOT_SMD:SOT-23",
    {"1": "LINE_IN_R", "2": "LINE_IN_L", "3": G}, "audio")
R("R1", "LINE_IN_L", "AUDIO_IN_L", "1k", "audio")
R("R2", "LINE_IN_R", "AUDIO_IN_R", "1k", "audio")
# R11/R12 (DNP): with R1/R2 they form a pad for hot sources; fit 1k for -6 dB (pro +4 dBu gear).
R("R11", "AUDIO_IN_L", G, "1k DNP", "audio", dnp=True)
R("R12", "AUDIO_IN_R", G, "1k DNP", "audio", dnp=True)
# LINE OUT: + leg of each differential output, DC-blocked (the outputs sit at ~2.5 V bias), 1k build-out,
# 100k bleed so the jack sits at 0 V DC. Single-ended level = 1 Vrms at 0 dBFS (half the differential swing).
# The 1k keeps a shorted ring (mono TS plug) or headphones from loading the + leg that J13 shares:
# -0.8 dB into a 10k line input; not a headphone output.
add("J9", "Connector_Audio:AudioJack3", "LINE OUT (3.5mm TRS)", JACK, {"T": "LINE_OUT_L", "R": "LINE_OUT_R", "S": G}, "audio")
for ch, cref, rs, rb in (("L", "C2", "R3", "R4"), ("R", "C3", "R5", "R6")):
    add(cref, "Device:C", "10u 25V X7R", C1206, {"1": f"AUDIO_OUT_{ch}+", "2": f"LO_{ch}"}, "audio")
    R(rs, f"LO_{ch}", f"LINE_OUT_{ch}", "1k", "audio")
    R(rb, f"LINE_OUT_{ch}", G, "100k", "audio")
# Differential outputs for outboard class-D amps (A+/A- inputs)
# Pin order R- R+ L+ L- (same as v3.3): with it both pairs reach J13 from bank D without crossing.
# R7-R10 100R in every leg: a shorted or mis-wired terminal no longer lands straight on the codec.
DIFF = {"1": ("R7", "AUDIO_OUT_R-", "DIFF_OUT_R-"), "2": ("R8", "AUDIO_OUT_R+", "DIFF_OUT_R+"),
        "3": ("R9", "AUDIO_OUT_L+", "DIFF_OUT_L+"), "4": ("R10", "AUDIO_OUT_L-", "DIFF_OUT_L-")}
for pin, (rref, src, dst) in DIFF.items():
    R(rref, dst, src, "100R", "audio")
add("J13", "Connector:Screw_Terminal_01x04", "DIFF OUT R- R+ L+ L-",
    "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-4-3.5-H_1x04_P3.50mm_Horizontal",
    {p: dst for p, (_, _, dst) in DIFF.items()}, "audio")

# ---------- STEMMA QT / Qwiic (I2C1), one port ----------
add("J15", "Connector_Generic:Conn_01x04", "STEMMA QT / QWIIC", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
    {"1": G, "2": V33D, "3": "D12_I2C1_SDA", "4": "D11_I2C1_SCL"}, "qwiic")
R("R40", "D12_I2C1_SDA", V33D, "4.7k DNP", "qwiic", dnp=True)
R("R41", "D11_I2C1_SCL", V33D, "4.7k DNP", "qwiic", dnp=True)

# ---------- mounting holes ----------
for i in range(4):
    add(f"H{i+1}", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, "mech")

POWER_FLAGS = ["VIN_IN", "VIN", G, V33D, V33A]

# What each DNP part is for (schematic notes, README)
DNP_NOTES = {
    "R40": "SDA pull-up to 3V3_D. Fit 4.7k (0805) when the Qwiic/I2C device has no pull-ups of its own "
           "(bare sensors, most non-Adafruit breakouts). Leave empty for Adafruit/SparkFun boards, which already have them.",
    "R41": "SCL pull-up to 3V3_D. Fit together with R40; same rule.",
    "R11": "LINE IN L attenuator (shunt after R1). Fit 1k for -6 dB when the source is pro +4 dBu gear; "
           "leave empty for consumer -10 dBV sources and synths.",
    "R12": "LINE IN R attenuator (shunt after R2). Fit together with R11; same rule.",
}


def check():
    nets = {}
    for ref, c in C.items():
        for p, n in c["pins"].items():
            nets.setdefault(n, []).append((ref, p))
    single = {n: v for n, v in nets.items() if len(v) < 2}
    assert not single, single
    sigs = {n for n in DFM.values() if n not in ("VIN", G, V33D, V33A) + tuple(NC)}
    on_headers = {n for _, _, _, pins in HEADERS.values() for n in pins}
    audio = {n for n in sigs if n.startswith("AUDIO_")}
    assert sigs - audio <= on_headers, sigs - audio - on_headers           # every GPIO reaches a socket
    rails = {V33D, V33A}
    for ref, (_, side, rows, pins) in HEADERS.items():
        assert len(pins) == 2 * rows, ref
        assert "VIN" not in pins and "VIN_IN" not in pins, ref                # VIN only on its own terminal
        for k, n in enumerate(pins):                                           # plug turned 180 deg: pin k -> 2N+1-k
            m = pins[2 * rows - 1 - k]
            if n in rails or m in rails:
                assert n in rails and m in rails, (ref, k + 1, n, m)          # 3V3 only ever meets 3V3
            if n == G and m != G:
                assert m not in rails, (ref, k + 1, n, m)
        if side in ("digital", "analog"):
            rail = V33D if side == "digital" else V33A
            assert pins[0] == rail and pins[1] == G, ref                   # pin 1 = 3V3, pin 2 = GND everywhere
            assert not any(p == (V33A if side == "digital" else V33D) for p in pins), ref
    digital = {n for r, (_, s, _, p) in HEADERS.items() if s == "digital" for n in p} - {G, V33D}
    analog = {n for r, (_, s, _, p) in HEADERS.items() if s == "analog" for n in p} - {G, V33A}
    assert all("_A" in n for n in analog) and not any("_A" in n and "SAI" not in n for n in digital)
    return nets


if __name__ == "__main__":
    n = check()
    print(len(C), "components,", len(n), "nets OK")
