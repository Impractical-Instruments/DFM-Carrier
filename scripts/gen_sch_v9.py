"""Generate the v3.4 schematic (KiCad 10 format) from design_v9.py.

Right half of the sheet: the circuit (label-based: every pin gets a net label).
Left half: the DFM -> carrier ADAPTER MAP, drawn in the same arrangement as the board (top view):
the five DFM banks with each pad's signal and the socket pin it lands on, and every socket with the
DFM pad behind each pin, colour-coded by signal type.

usage: python gen_sch_v9.py out.kicad_sch   (writes sch_uuids_v9.json next to it for gen_pcb_v9.py)
"""
import json, os, re, sys, uuid
import design_v9 as D

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
SYMDIR = os.environ.get("KICAD_SYMBOL_DIR", "C:/Program Files/KiCad/10.0/share/kicad/symbols")
DAISY_SYM = os.path.join(HERE, "..", "lib", "Daisy-Boards.kicad_sym")
U = lambda: str(uuid.uuid4())
ROOT = str(uuid.uuid5(uuid.NAMESPACE_URL, "impractical-instruments/" + D.PROJECT))   # stable root sheet id
q = lambda s: s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def block(text, start):
    d = 0
    for i in range(start, len(text)):
        if text[i] == '(':
            d += 1
        elif text[i] == ')':
            d -= 1
            if d == 0:
                return text[start:i + 1]


def raw_symbol(lib, name):
    path = DAISY_SYM if lib == "Daisy-Boards" else f"{SYMDIR}/{lib}.kicad_sym"
    t = open(path, encoding="utf8").read()
    i = t.find(f'(symbol "{name}"')
    assert i >= 0, (lib, name)
    b = block(t, i)
    m = re.search(r'\(extends "([^"]+)"\)', b)
    if m:  # flatten: take the parent body, keep the child's name and value
        parent = m.group(1)
        pb = block(t, t.find(f'(symbol "{parent}"'))
        pb = pb.replace(f'(symbol "{parent}"', f'(symbol "{name}"', 1)
        pb = re.sub(rf'\(symbol "{re.escape(parent)}_(\d+)_(\d+)"', rf'(symbol "{name}_\1_\2"', pb)
        pb = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{name}"', pb, count=1)
        return pb
    return b


libsyms, symunits = {}, {}


def get_symbol(lib_id):
    if lib_id in libsyms:
        return libsyms[lib_id]
    lib, name = lib_id.split(":")
    b = raw_symbol(lib, name)
    b = b.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)
    libsyms[lib_id] = b
    units = {}
    for m in re.finditer(rf'\(symbol "{re.escape(name)}_(\d+)_(\d+)"', b):
        sub = block(b, m.start())
        u = int(m.group(1))
        for pm in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)[\s\S]*?\(number "([^"]+)"', sub):
            units.setdefault(u, []).append((pm.group(4), float(pm.group(1)), float(pm.group(2)), int(pm.group(3))))
    symunits[lib_id] = units
    return b


items = []


def font(size, bold=False):
    return f'(font (size {size} {size}){" (thickness %.3f) (bold yes)" % (size * 0.2) if bold else ""})'


def label(net, x, y, pin_rot):
    ang = {0: 180, 180: 0, 90: 270, 270: 90}[pin_rot]
    just = "left" if ang in (0, 90) else "right"
    # global labels: the net is named exactly as on the PCB (local labels would add a "/" sheet prefix)
    items.append(f'(global_label "{q(net)}" (shape passive) (at {x:.2f} {y:.2f} {ang}) (fields_autoplaced yes) '
                 f'(effects {font(1.27)} (justify {just})) (uuid "{U()}") '
                 f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:.2f} {y:.2f} 0) (effects {font(1.27)} (hide yes))))')


def text(s, x, y, size=1.27, bold=False, just="left bottom", rot=0):
    items.append(f'(text "{q(s)}" (exclude_from_sim no) (at {x:.2f} {y:.2f} {rot}) '
                 f'(effects {font(size, bold)} (justify {just})) (uuid "{U()}"))')


def rect(x0, y0, x1, y1, fill=None, w=0.15, dash=False):
    f = f'(fill (type color) (color {fill[0]} {fill[1]} {fill[2]} 1))' if fill else '(fill (type none))'
    items.append(f'(rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) '
                 f'(stroke (width {w}) (type {"dash" if dash else "default"})) {f} (uuid "{U()}"))')


def line(pts, w=0.3, color=None, dash=False):
    c = f' (color {color[0]} {color[1]} {color[2]} 1)' if color else ''
    xy = " ".join(f"(xy {x:.2f} {y:.2f})" for x, y in pts)
    items.append(f'(polyline (pts {xy}) (stroke (width {w}) (type {"dash" if dash else "default"}){c}) '
                 f'(fill (type none)) (uuid "{U()}"))')


sym_uuid = {}


def place(ref, lib_id, value, fp, pins, x, y, unit=1, extra=None, hide_ref=False, dnp=False):
    st = get_symbol(lib_id)
    units = symunits[lib_id]
    uid = U()
    sym_uuid.setdefault(ref, uid)

    def libpos(k, dx, dy):   # field position and angle as the library draws them (e.g. Device:R: vertical, beside the body)
        m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)' % k, st)
        return (x + float(m.group(1)), y - float(m.group(2)), float(m.group(3) or 0)) if m else (x + dx, y + dy, 0)
    rp, vp = libpos("Reference", 0, -3), libpos("Value", 0, -5.5)
    props = [("Reference", ref, *rp), ("Value", value, *vp), ("Footprint", fp, x, y + 3, 0), ("Datasheet", "", x, y + 3, 0)]
    props += [(k, v, x, y + 3, 0) for k, v in (extra or {}).items()]
    pl = []
    for k, v, px, py, ang in props:
        hide = (k not in ("Reference", "Value")) or (hide_ref and k == "Reference")
        pl.append(f'(property "{k}" "{q(v)}" (at {px:.2f} {py:.2f} {ang:g}){" (hide yes)" if hide else ""} (effects {font(1.27)}))')
    mypins = units.get(unit, []) + units.get(0, [])
    allpins = dict.fromkeys(p[0] for u in units.values() for p in u)
    pinl = " ".join(f'(pin "{n}" (uuid "{U()}"))' for n in allpins)
    items.append(f'(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} 0) (unit {unit}) (exclude_from_sim no) '
                 f'(in_bom {"no" if ref.startswith(("H", "#")) else "yes"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (fields_autoplaced yes) (uuid "{uid}") '
                 + " ".join(pl) + " " + pinl +
                 f' (instances (project "{D.PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit {unit})))))')
    done = set()
    for n, px, py, rot in mypins:
        if n in pins and (px, py) not in done:
            done.add((px, py))
            label(pins[n], x + px, y - py, rot)
        elif n not in pins and lib_id != "power:PWR_FLAG" and (px, py) not in done:
            items.append(f'(no_connect (at {x + px:.2f} {y - py:.2f}) (uuid "{U()}"))')


snap = lambda v: round(v / 2.54) * 2.54

# =====================================================================================================
# 1. CIRCUIT (right half of an A1 sheet)
# =====================================================================================================
X0 = 452.12
POS = {"U1": (X0 + 66.04, 116.84)}
for ref, (x, y) in {"J3": (660.4, 63.5), "J4": (660.4, 104.14), "J7": (660.4, 139.7), "J5": (660.4, 170.18),
                    "J2": (782.32, 71.12), "J6": (782.32, 132.08)}.items():
    POS[ref] = (x, y)
grid = {   # (origin, columns, column pitch, row pitch, refs); None leaves a cell empty
    "audio": ((X0 + 10.16, 228.6), 7, 27.94, 45.72, ["J8", None, "D2", "R1", "R2", "R11", "R12",
                                                     "J9", "C2", "R3", "R4", "C3", "R5", "R6",
                                                     "R7", "R8", "R9", "R10", None, None, "J13"]),
    "power": ((767.08, 182.88), 3, 25.4, 33.02, ["J1", "D1", "C1"]),
    "qwiic": ((660.4, 228.6), 3, 33.02, 33.02, ["J15", "R40", "R41"]),
    "mech": ((754.38, 228.6), 2, 33.02, 33.02, ["H1", "H2", "H3", "H4"]),
}
for g, ((bx, by), ncol, px, py, refs) in grid.items():
    for k, ref in enumerate(refs):
        if ref:
            POS[ref] = (bx + (k % ncol) * px, by + (k // ncol) * py)
assert set(POS) == set(D.C), set(D.C) ^ set(POS)

heads = [("DAISY SEED2 DFM (U1)", X0, 66.04),
         ("DIGITAL SOCKETS - top edge, 3V3_D", 627.38, 45.72), ("ANALOG + POWER SOCKETS - bottom edge", 749.3, 45.72),
         ("POWER IN: J1 -> SS34 -> VIN", 749.3, 167.64),
         ("AUDIO END (left edge): LINE IN, LINE OUT (+ leg, DC-blocked), DIFF OUT (100R per leg)", X0, 210.82),
         ("STEMMA QT / QWIIC (I2C1)", 640.08, 210.82), ("MECHANICAL", 744.22, 210.82)]
for s, x, y in heads:
    text(s, x, y, 2.0, bold=True)

for ref, c in D.C.items():
    x, y = POS[ref]
    place(ref, c["sym"], c["value"], c["fp"], c["pins"], snap(x), snap(y), 1, c["extra"] or None, dnp=c["dnp"])
for i, net in enumerate(D.POWER_FLAGS):
    place(f"#FLG0{i+1}", "power:PWR_FLAG", "PWR_FLAG", "", {"1": net}, snap(X0 + 10 + i * 25.4), snap(375), hide_ref=True)
text("Power flags", X0, 365.76, 1.5)

notes = [
    "NOTES",
    "1. Sockets: 2-row 2.54 mm female headers (J2-J7). Every socket starts 3V3, GND (pins 1, 2) and ends GND, 3V3 (last two pins),",
    "    so a plug turned 180 degrees still lands 3V3 on 3V3 and GND on GND. Signals run in Daisy order.",
    "    Top edge = digital (3V3_D): J3 BUS (SPI1, I2C1, UART1), J4 SAI2, J5 SD card, J7 USB (full speed).",
    "    Bottom edge = analog (3V3_A): J2 ANALOG (A0-A6, A12, A13, DAC1, DAC2), plus J6 3V3 OUT (3V3_D, 3V3_A, GND only).",
    "2. 3V3-only inputs (not 5 V tolerant, marked * on the board): A2 (D17), A3 (D18), A6 (D21), A7/DAC2 (D22), A8/DAC1 (D23).",
    "3. LINE IN J8: D2 clamps ESD at the jack; R1/R2 1k series. The DFM inputs are AC-coupled on the module; 1 Vrms (3.6 Vpp) max.",
    "    R11/R12 (DNP) make a -6 dB pad with R1/R2 for +4 dBu sources.",
    "4. LINE OUT J9: the + leg of each differential output through 10u (blocks the ~2.5 V bias) and 1k; 100k bleed keeps the jack at 0 V DC.",
    "    Single-ended level is 1 Vrms at 0 dBFS (half the differential swing). The 1k limits what a mono plug or headphones can load the shared + leg with.",
    "5. DIFF OUT J13 (3.5 mm screw terminal), top to bottom R- R+ L+ L-, 100R (R7-R10) in every leg: for amps with A+/A- inputs.",
    "6. Power: 9 V or 12 V DC into J1 (+ = pin 1); D1 blocks a reversed supply. The codec needs VIN >= 6.1 V (module max 15 V); USB alone runs the MCU, sensors and sockets only.",
    "7. U1 = all five DFM sockets: fit 5x Amphenol 20021311-00010T4LF; solder with the module plugged in.",
    "",
    "DNP PARTS - what they are for:",
] + [f"  {ref}: {txt}" for ref, txt in D.DNP_NOTES.items()]
for i, n in enumerate(notes):
    text(n, X0, 393.7 + i * 5.08, 2.0 if i == 0 or n.startswith("DNP") else 1.5, bold=(i == 0 or n.startswith("DNP")))

# =====================================================================================================
# 2. ADAPTER MAP (left half): same arrangement as the board, top view
# =====================================================================================================
COL = {"digital": (205, 222, 255), "analog": (205, 240, 205), "audio": (255, 222, 190), "3V3_D": (255, 205, 205),
       "3V3_A": (255, 228, 242), "GND": (226, 226, 226), "VIN": (255, 244, 170), "nc": (255, 255, 255)}


def kind(net):
    if net in ("GND",):
        return "GND"
    if net in ("VIN", "VIN_IN"):
        return "VIN"
    if net in ("3V3_D", "3V3_A"):
        return net
    if net in D.NC:
        return "nc"
    if net.startswith(("AUDIO_", "LINE_", "LO_", "DIFF_")):
        return "audio"
    if re.match(r"D\d+_A\d+", net):
        return "analog"
    return "digital"


# where each net lands on the carrier
dest = {}
for ref, (_, _, _, pins) in D.HEADERS.items():
    for i, n in enumerate(pins):
        dest.setdefault(n, []).append(f"{ref}.{i + 1}")
for ref, c in D.C.items():
    if ref.startswith(("J8", "J9", "J13", "J15")):
        for p, n in c["pins"].items():
            dest.setdefault(n, []).append(f"{ref}.{p}")
dest["AUDIO_IN_L"], dest["AUDIO_IN_R"] = ["R1 > J8.T"], ["R2 > J8.R"]
for pin, (rref, src, _) in D.DIFF.items():
    dest[src] = [f"{rref} > J13.{pin}"]
dest["AUDIO_OUT_L+"].append("C2 > J9.T")
dest["AUDIO_OUT_R+"].append("C3 > J9.R")
dest["GND"] = ["every socket + pour"]
dest["3V3_D"] = ["J3 J4 J5 J7 J15 J6"]
dest["3V3_A"] = ["J2 J6"]
dest["VIN"] = ["D1 < J1.1"]
dest["AUDIO_VCOM"] = ["not used"]
pad_of = {n: "/".join(p for p, m in D.DFM.items() if m == n) for n in set(D.DFM.values())}   # rails list every pad

AX, AY = 20.0, 28.0
text("DFM -> CARRIER ADAPTER MAP", AX, AY, 3.0, bold=True)
text("Top view, same arrangement as the board. Each DFM pad shows the socket pin it lands on; each socket pin shows the DFM pad behind it.",
     AX, AY + 6, 1.5)
lx = AX
for k, lab in (("digital", "digital I/O"), ("analog", "analog I/O (ADC/DAC)"), ("audio", "audio"), ("3V3_D", "3V3_D"),
               ("3V3_A", "3V3_A"), ("GND", "GND"), ("VIN", "VIN / VIN_IN")):
    rect(lx, AY + 10, lx + 5, AY + 14, COL[k])
    text(lab, lx + 6.5, AY + 13.3, 1.5)
    lx += 12 + len(lab) * 1.25

BX0, BY0, BX1, BY1 = 15.0, 52.0, 425.0, 318.0       # board outline
rect(BX0, BY0, BX1, BY1, w=0.6)
text("CARRIER BOARD (top view)", BX0 + 2, BY0 - 1.5, 1.8, bold=True)
text("TOP EDGE: DIGITAL I/O (3V3_D)", 220, BY0 + 6, 2.0, bold=True, just="left bottom")
text("BOTTOM EDGE: ANALOG I/O (3V3_A) + POWER", 150, BY1 - 3, 2.0, bold=True)
text("LEFT END: AUDIO + QWIIC", BX0 + 3, BY0 + 6, 2.0, bold=True)
text("USB EDGE (module end)", BX1 - 3, 185, 2.0, bold=True, just="left bottom", rot=90)

CW, CH = 14.0, 8.0


def socket(ref, x, y):
    """Draw a 2-row socket as seen on the board: odd pins on the upper row, pin 1 at the left."""
    name, side, rows, pins = D.HEADERS[ref]
    text(f"{ref} {name}  (2x{rows} socket)", x, y - 1.5, 1.6, bold=True)
    for i, n in enumerate(pins):
        col, row = i // 2, i % 2
        x0, y0 = x + col * CW, y + row * CH
        rect(x0, y0, x0 + CW, y0 + CH, COL[kind(n)])
        text(f"{i + 1}  {D.SHORT.get(n, n)}", x0 + 1, y0 + 3.2, 1.3, bold=True)
        sub = D.daisy_name(n).split()[0] if kind(n) in ("digital", "analog") else ""
        pad = pad_of.get(n, "")
        text(f"{sub} {'pad ' + pad if sub else ''}".strip(), x0 + 1, y0 + 6.6, 1.1)
    return x + rows * CW, y + 2 * CH


def table(title, x, y, rows, widths=(10, 30, 36)):
    """rows: [(c0, c1, c2, net)]"""
    text(title, x, y - 1.5, 1.6, bold=True)
    for r, (a, b, c, net) in enumerate(rows):
        y0 = y + r * 5.0
        xs = x
        for v, w in zip((a, b, c), widths):
            rect(xs, y0, xs + w, y0 + 5.0, COL[kind(net)])
            text(v, xs + 1, y0 + 3.6, 1.2)
            xs += w
    return x + sum(widths), y + len(rows) * 5.0


# top edge sockets (digital), in board order left -> right
anchors = {}
sx = 112.0
for ref in ("J3", "J4", "J5", "J7"):
    x1, y1 = socket(ref, sx, 64.0)
    anchors[ref] = ((sx + x1) / 2, y1)
    sx = x1 + 6.0
# module with its banks (positions follow the module: D top-left, E top-right, C bottom-left, B + A bottom-right)
MX0, MY0, MX1, MY1 = 120.0, 112.0, 410.0, 250.0
rect(MX0, MY0, MX1, MY1, w=0.5)
text("DAISY SEED2 DFM (module, top view)", MX0 + 95, MY0 + 7, 2.0, bold=True)
BANK_TITLE = {"A": "BANK A  power", "B": "BANK B  SPI1 / I2C1 / UART1 / USB", "C": "BANK C  ADC / DAC",
              "D": "BANK D  audio + misc", "E": "BANK E  SAI2 / SDMMC"}
BANK_XY = {"D": (MX0 + 6, MY0 + 16), "E": (MX1 - 6 - 84, MY0 + 16),
           "C": (MX0 + 6, MY0 + 76), "B": (MX0 + 100, MY0 + 76), "A": (MX1 - 6 - 84, MY0 + 76)}
bank_box = {}
for bank, (bx, by) in BANK_XY.items():
    rows = []
    for k in range(1, 11):
        p = f"{bank}{k}"
        n = D.DFM[p]
        rows.append((p, D.daisy_name(n) if kind(n) in ("digital", "analog") else n, ", ".join(dest.get(n, [])), n))
    x1, y1 = table(BANK_TITLE[bank], bx, by, rows, (9, 33, 42))
    bank_box[bank] = (bx, by, x1, y1)
# bottom edge sockets
x1, y1 = socket("J2", 120.0, 272.0); anchors["J2"] = ((120 + x1) / 2, 272.0)
x1, y1 = socket("J6", 300.0, 272.0); anchors["J6"] = ((300 + x1) / 2, 272.0)
j1 = D.C["J1"]["pins"]
table("J1 VIN IN (screw terminal)", x1 + 10, 276.0, [
    ("1 +", j1["1"], "D1 SS34 > VIN (DFM A1/A2)", j1["1"]),
    ("2", j1["2"], "", j1["2"])], (9, 20, 40))
# left end: audio + qwiic
LX = 22.0
pin = lambda c, p: c["pins"].get(p, "")
q15 = D.C["J15"]
lrows = [(p, n, f"DFM {pad_of.get(n, '')}" + (f" (R{40 if 'SDA' in n else 41} DNP pull-up)" if 'I2C' in n else ""), n)
         for p, n in sorted(q15["pins"].items())]
_, ly = table("J15 STEMMA QT / QWIIC", LX, 66.0, lrows, (8, 32, 46))
_, ly = table("J8 LINE IN (3.5 mm TRS)", LX, ly + 12, [
    ("T", "LINE_IN_L", "D2 ESD, R1 1k > DFM D1 (IN_L)", "LINE_IN_L"),
    ("R", "LINE_IN_R", "D2 ESD, R2 1k > DFM D2 (IN_R)", "LINE_IN_R"),
    ("S", "GND", "", "GND")], (8, 32, 46))
_, ly = table("J9 LINE OUT (3.5 mm TRS)", LX, ly + 12, [
    ("T", "LINE_OUT_L", "DFM D5 (L+) > C2 10u > R3 1k", "LINE_OUT_L"),
    ("R", "LINE_OUT_R", "DFM D6 (R+) > C3 10u > R5 1k", "LINE_OUT_R"),
    ("S", "GND", "", "GND")], (8, 32, 46))
_, ly = table("J13 DIFF OUT (3.5 mm screw terminal)", LX, ly + 12, [
    (p, n, f"{D.DIFF[p][0]} 100R < DFM {pad_of[D.DIFF[p][1]]}", n) for p, n in sorted(D.C["J13"]["pins"].items())], (8, 32, 46))

# bank -> socket flow lines (colour = signal type); the tables give the exact pin
def mid_top(b):
    x0, y0, x1, _ = bank_box[b]; return ((x0 + x1) / 2, y0 - 4)
def mid_bot(b):
    x0, _, x1, y1 = bank_box[b]; return ((x0 + x1) / 2, y1)
flows = [("E", "J5", "digital", "top"), ("E", "J4", "digital", "top"), ("D", "J4", "digital", "top"), ("D", "J7", "digital", "top"),
         ("B", "J3", "digital", "top"), ("B", "J7", "digital", "top"), ("C", "J2", "analog", "bot"), ("D", "J2", "analog", "bot"),
         ("A", "J6", "VIN", "bot")]
dark = {"digital": (40, 80, 200), "analog": (30, 140, 30), "VIN": (170, 140, 0), "audio": (210, 110, 0)}
for b, ref, k, side in flows:
    a = mid_top(b) if side == "top" else mid_bot(b)
    t = anchors[ref]
    line([a, t], 0.35, dark[k], dash=True)
x0, y0, _, y1 = bank_box["D"]
line([(x0, (y0 + y1) / 2), (LX + 86, (y0 + y1) / 2)], 0.35, dark["audio"], dash=True)
x0, y0, x1, _ = bank_box["B"]
line([(x0, y0 - 2), (LX + 86, 80)], 0.35, dark["digital"], dash=True)
text("Dashed lines: which bank feeds which socket.", 300, 300, 1.5)

# =====================================================================================================
sch = (f'(kicad_sch (version 20250610) (generator "eeschema") (generator_version "9.99") (uuid "{ROOT}") (paper "A1") '
       f'(title_block (title "{D.TITLE}") (date "{D.DATE}") (rev "{D.REV}") (company "Impractical Instruments") '
       f'(comment 1 "Female sockets: digital top, analog bottom, audio end; VIN via J1")) '
       f'(lib_symbols ' + "\n".join(libsyms.values()) + ')\n' + "\n".join(items) +
       '\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
open(OUT, "w", encoding="utf8").write(sch)
json.dump({"root": ROOT, "symbols": sym_uuid}, open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "sch_uuids_v9.json"), "w"), indent=1)
print("wrote", OUT, len(sch))
