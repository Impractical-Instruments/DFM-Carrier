"""Place the v3.4 board (KiCad 10 pcbnew). Routing is added afterwards (preroute_v9.py + Freerouting).

Board, top view (114 x 72 mm):
  top edge    : digital sockets J3 BUS, J4 SAI2, J7 USB, J5 SD (3V3_D)
  bottom edge : analog socket J2, power socket J6, SS34 + 47u (3V3_A side)
  left end    : STEMMA QT J15, LINE IN J8, LINE OUT J9, DIFF OUT J13 (audio end)
  right end   : the DFM module, USB edge flush with the board edge

usage: python gen_pcb_v9.py sch_uuids_v9.json out.kicad_pcb
"""
import json, os, sys
import pcbnew
import design_v9 as D

UUIDS, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FPROOT = os.environ.get("KICAD_FOOTPRINT_DIR", "C:/Program Files/KiCad/10.0/share/kicad/footprints")
LIBS = {"Daisy-Boards": os.path.join(HERE, "..", "lib", "Daisy-Boards.pretty")}
ids = json.load(open(UUIDS))
mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
W, H = 114.0, 72.0
OFF = 30.0                      # board sits at (30, 30) on the sheet; every coordinate below is board-relative

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
nets = {}
for c in D.C.values():
    for n in c["pins"].values():
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni

# ---------------- placement: ref -> (x, y, rot) ----------------
P = {"U1": (59.0, 48.0, 0)}                       # module x59..114, y20..48; USB edge flush right
TOP_Y, BOT_Y = 8.0, 60.0                          # odd-pin row of the top / bottom sockets
SOCKET_X = {"J3": 26.0, "J4": 52.0, "J5": 78.0, "J7": 100.0, "J2": 40.0, "J6": 78.0}   # J7 sits right above bank B9/B10
for ref, x in SOCKET_X.items():
    P[ref] = (x, TOP_Y if D.HEADERS[ref][1] == "digital" else BOT_Y, 90)   # rot 90: pin 1 left, odd row on top
P["J15"] = (3.6, 13.0, 270)                       # Qwiic, mouth to the left edge
P["R40"], P["R41"] = (11.5, 11.5, 0), (11.5, 14.5, 0)
P["J8"] = (1.5, 25.0, 90)                         # LINE IN, nose through the left edge
P["J9"] = (1.5, 37.0, 90)                         # LINE OUT
P["J13"] = (5.04, 47.5, 270)                      # DIFF OUT terminal, wire entry at the left edge
P["R1"], P["R2"] = (18.0, 22.5, 0), (18.0, 25.5, 0)
# line-out chains: right channel on top (its + leg taps the northern bottom-layer feed), left below
P["C3"], P["R5"], P["R6"] = (24.0, 33.0, 180), (18.5, 33.0, 180), (18.5, 36.0, 0)
P["C2"], P["R3"], P["R4"] = (24.0, 40.0, 180), (18.5, 40.0, 180), (18.5, 43.0, 0)
P["D1"] = (91.0, 56.0, 180)                       # anode (VIN_IN) left, cathode (VIN) right
P["C1"] = (101.5, 59.0, 0)
for i, (x, y) in enumerate([(4, 4), (110, 4), (4, 68), (110, 68)]):
    P[f"H{i+1}"] = (x, y, 0)
assert set(P) == set(D.C), set(P) ^ set(D.C)

for ref, c in D.C.items():
    lib, name = c["fp"].split(":")
    fp = pcbnew.FootprintLoad(LIBS.get(lib, f"{FPROOT}/{lib}.pretty"), name)
    assert fp is not None, (ref, c["fp"])
    fp.SetReference(ref); fp.SetValue(c["value"]); fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetPath(pcbnew.KIID_PATH(f"/{ids['symbols'][ref]}"))
    x, y, rot = P[ref]
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(V(x, y))
    for p in fp.Pads():
        n = c["pins"].get(p.GetNumber())
        if n:
            p.SetNet(nets[n])
        elif ref == "U1" and D.DFM.get(p.GetNumber()) in D.NC:   # match the schematic's name for a no-connect pin
            nc = f"unconnected-(U1-{D.DFM[p.GetNumber()]}-Pad{p.GetNumber()})"
            if nc not in nets:
                nets[nc] = pcbnew.NETINFO_ITEM(b, nc); b.Add(nets[nc])
            p.SetNet(nets[nc])
    fp.Value().SetVisible(False)
    if c["dnp"]:
        fp.SetDNP(True)                                   # listed in the BOM as DNP, left out of the pick-and-place
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    for k, v in (c["extra"] or {}).items():
        fp.SetField(k, v)
        fp.GetField(k).SetVisible(False)
    if ref == "U1":                                       # library silk notes are below the 0.8 mm minimum
        for it in fp.GraphicalItems():
            if it.GetClass() == "PCB_TEXT":
                it.SetTextSize(V(0.8, 0.8)); it.SetTextThickness(mm(0.12))
    if ref.startswith(("J", "H")) or ref == "U1":
        fp.Reference().SetVisible(False)
    else:
        fp.Reference().SetTextSize(V(0.8, 0.8)); fp.Reference().SetTextThickness(mm(0.12))
        if not c["dnp"]:                                  # fitted passives: refs on F.Fab (assembly drawing), as in v3.3
            fp.Reference().SetLayer(pcbnew.F_Fab)
    b.Add(fp)

# ---------------- outline ----------------
for a, c in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)


def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, h="center", v="center", rot=0, bold=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(V(size, size)); t.SetTextThickness(mm(max(0.1, size * (0.2 if bold else 0.15))))
    t.SetHorizJustify({"left": pcbnew.GR_TEXT_H_ALIGN_LEFT, "center": pcbnew.GR_TEXT_H_ALIGN_CENTER,
                       "right": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[h])
    t.SetVertJustify({"top": pcbnew.GR_TEXT_V_ALIGN_TOP, "center": pcbnew.GR_TEXT_V_ALIGN_CENTER,
                      "bottom": pcbnew.GR_TEXT_V_ALIGN_BOTTOM}[v])
    if rot:
        t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    b.Add(t)
    return t


# ---------------- front silk: per-pin socket labels (odd row above, even row below) ----------------
for ref, (name, side, rows, pins) in D.HEADERS.items():
    x0, y0, _ = P[ref]
    for i, n in enumerate(pins):
        col, even = i // 2, i % 2
        px = x0 + col * 2.54
        lab = D.SHORT.get(n, n)
        if even:   # below the socket body, reading downwards
            text(lab, px, y0 + 2.54 + 4.8, 0.8, h="right", rot=90)
        else:      # above the socket body
            text(lab, px, y0 - 2.2, 0.8, h="left", rot=90)
    cx = x0 + 2.54 * (rows - 1) / 2
    if side == "digital":   # top edge: title to the left of the socket, clear of the pin labels
        text(f"{ref} {name}", x0 - 3.0, y0 + 1.27, 0.8, h="right", bold=True)
    else:
        text(f"{ref} {name}", cx, y0 - 7.9, 0.8, bold=True)
    text("1", x0 - 2.0, y0, 0.8)                                          # pin-1 marker

text("DIGITAL I/O · 3V3_D", 57.0, 1.3, 0.8)
text("ANALOG I/O · 3V3_A", 22.0, H - 1.3, 0.8, h="left")
text("STEMMA QT", 9.0, 7.3, 0.8, h="left")
text("GND 3V3 SDA SCL", 0.8, 18.3, 0.8, h="left")
text("LINE IN", 15.5, 29.6, 0.8, h="left")
text("LINE OUT", 15.5, 46.2, 0.8, h="left")
text("DIFF OUT", 1.0, 44.2, 0.8, h="left")
j13 = next(f for f in b.GetFootprints() if f.GetReference() == "J13")
for p in j13.Pads():                 # terminal labels beside each screw, from the real pad positions
    px, py = (pcbnew.ToMM(v) for v in p.GetPosition())
    text({"1": "R-", "2": "R+", "3": "L+", "4": "L-"}[p.GetNumber()], 10.0, py, 0.9, h="left")
text("DAISY SEED2 DFM CARRIER v0.3.4", 31.5, 40.5, 1.0, h="left", bold=True)
text("Impractical Instruments", 31.5, 42.4, 0.8, h="left")
text("VIN 7-15V on J6 pin 1 (codec)\n3V3-only: A2 A3 A6 A7 A8\nPin tables on the back", 31.5, 45.0, 0.8, h="left", v="top")

# ---------------- back silk: full pin tables (Daisy pin names) ----------------
# anchors (mirrored text grows towards -x); chosen to stay clear of the DFM's through-hole banks
TABLES = {"J3": (58.0, 15.0), "J2": (58.0, 27.0), "J6": (58.0, 46.5), "J5": (98.0, 15.0), "J7": (98.0, 26.0), "J4": (98.0, 33.0)}
for ref, (x0, y0) in TABLES.items():
    name, side, rows, pins = D.HEADERS[ref]
    text(f"{ref} {name}", x0, y0, 0.9, pcbnew.B_SilkS, h="left", v="center", bold=True)
    t1 = "\n".join(f"{2*i+1:>2} {D.daisy_name(pins[2*i])}" for i in range(rows))
    t2 = "\n".join(f"{2*i+2:>2} {D.daisy_name(pins[2*i+1])}" for i in range(rows))
    for s, dx in ((t1, 0), (t2, -12.5)):
        text(s, x0 + dx, y0 + 1.5, 0.8, pcbnew.B_SilkS, h="left", v="top")
text("J13 DIFF OUT: R- R+ L+ L-  (DFM D7 D6 D5 D4)\nJ9 LINE OUT: + legs via 10u/100R\nJ8 LINE IN -> 1k -> DFM D1/D2\n"
     "R40/R41 (DNP): 4.7k I2C pull-ups for\nsensors without their own", 58.0, 52.0, 0.8, pcbnew.B_SilkS, h="left", v="top")

# ---------------- GND pours, both layers (filled after routing) ----------------
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets["GND"])
    z.SetMinThickness(mm(0.25)); z.SetLocalClearance(mm(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]:
        ol.Append(mm(x), mm(y))
    b.Add(z)

for it in list(b.GetFootprints()) + list(b.GetDrawings()) + list(b.Zones()):
    it.Move(V(OFF, OFF))
tb = b.GetTitleBlock()
tb.SetTitle(D.TITLE); tb.SetRevision(D.REV); tb.SetCompany("Impractical Instruments"); tb.SetDate(D.DATE)
b.GetPageSettings()
pcbnew.SaveBoard(OUT, b)

# ---------------- report: pad positions of interest, courtyard overlaps ----------------
def cy(f):
    c = f.GetCourtyard(pcbnew.F_Cu)
    bb = c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)
    return [pcbnew.ToMM(v) - OFF for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())]
fps = {f.GetReference(): f for f in b.GetFootprints()}
boxes = {r: cy(f) for r, f in fps.items()}
over = [(r1, r2) for i, r1 in enumerate(boxes) for r2 in list(boxes)[i + 1:]
        if boxes[r1][0] < boxes[r2][2] and boxes[r2][0] < boxes[r1][2] and boxes[r1][1] < boxes[r2][3] and boxes[r2][1] < boxes[r1][3]]
print("saved", OUT)
print("courtyard overlaps:", over)
for r in sys.argv[3:]:
    f = fps[r]
    print(r, "courtyard", [round(v, 2) for v in boxes[r]],
          {p.GetNumber(): tuple(round(pcbnew.ToMM(v) - OFF, 2) for v in p.GetPosition()) for p in f.Pads()})
