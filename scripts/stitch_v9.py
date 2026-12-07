"""Add GND stitching vias on a staggered grid wherever they clear every other item, fill zones, then drop any
stitching via that does not land in GND copper on BOTH layers (would be dangling), and refill.
usage: stitch_v9.py in.kicad_pcb out.kicad_pcb [pitch_mm]   (unchanged from v3.3 apart from the name)"""
import sys, math
import pcbnew

IN, OUT = sys.argv[1], sys.argv[2]
PITCH = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
b = pcbnew.LoadBoard(IN)
mm, F = pcbnew.ToMM, pcbnew.FromMM
gnd = b.FindNet("GND")
VIA_D, DRILL, CLR, EDGE, HOLE_GAP = 0.6, 0.3, 0.35, 1.2, 0.5
bb = b.GetBoardEdgesBoundingBox()
x0, y0, x1, y1 = mm(bb.GetLeft()) + EDGE, mm(bb.GetTop()) + EDGE, mm(bb.GetRight()) - EDGE, mm(bb.GetBottom()) - EDGE

segs, circles, holes, rects = [], [], [], []
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = mm(t.GetPosition())
        holes.append((p[0], p[1], mm(t.GetDrillValue()) / 2))                       # every via, GND included
        if t.GetNetCode() != gnd.GetNetCode():
            circles.append((p[0], p[1], mm(t.GetWidth(pcbnew.F_Cu)) / 2))
    elif t.GetNetCode() != gnd.GetNetCode():
        s, e = mm(t.GetStart()), mm(t.GetEnd()); segs.append((s[0], s[1], e[0], e[1], mm(t.GetWidth()) / 2))
for f in b.GetFootprints():
    for p in f.Pads():                                                               # every pad, GND included
        pb = p.GetBoundingBox()
        rects.append((mm(pb.GetLeft()), mm(pb.GetTop()), mm(pb.GetRight()), mm(pb.GetBottom())))
    if f.GetReference().startswith("H"):
        c = mm(f.GetPosition()); circles.append((c[0], c[1], 3.5))


def dseg(px, py, s):
    x1_, y1_, x2_, y2_, r = s
    dx, dy = x2_ - x1_, y2_ - y1_; l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((px - x1_) * dx + (py - y1_) * dy) / l2))
    return math.hypot(px - (x1_ + t * dx), py - (y1_ + t * dy)) - r


def ok(x, y):
    r = VIA_D / 2 + CLR
    if any(dseg(x, y, s) < r for s in segs): return False
    if any(math.hypot(x - cx, y - cy) - cr < r for cx, cy, cr in circles): return False
    if any(math.hypot(x - hx, y - hy) - hr < DRILL / 2 + HOLE_GAP for hx, hy, hr in holes): return False
    if any(rx0 - r < x < rx1 + r and ry0 - r < y < ry1 + r for rx0, ry0, rx1, ry1 in rects): return False
    return True


added = []
y, row = y0, 0
while y <= y1:
    x = x0 + (row % 2) * PITCH / 2
    while x <= x1:
        if ok(x, y):
            v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(F(x), F(y))); v.SetWidth(F(VIA_D)); v.SetDrill(F(DRILL))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gnd); b.Add(v); added.append(v)
            circles.append((x, y, VIA_D / 2)); holes.append((x, y, DRILL / 2))
        x += PITCH
    y += PITCH; row += 1
zones = [z for z in b.Zones() if z.GetNetname() == "GND"]
for it in range(3):                    # removing a via can isolate a pour island, so iterate
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    bad = []
    for v in added:
        p = v.GetPosition()
        on = [any(z.GetLayer() == L and z.GetFilledPolysList(L).Contains(p) for z in zones) for L in (pcbnew.F_Cu, pcbnew.B_Cu)]
        if not all(on): bad.append(v)
    for v in bad:
        b.Remove(v); added.remove(v)
    if not bad: break
pcbnew.SaveBoard(OUT, b)
print("stitching vias kept:", len(added))
