"""Hand-route (and lock) the critical nets on the placed v3.4 board before autorouting the rest.

Audio outputs, top layer, 0.25 mm traces at 0.5 mm pitch inside a pair, 1.0 mm between the R and L pairs:
  DFM bank D -> west along y 27..29 -> down the corridor at x 27.5..29.5 -> west through R7-R10 (100R) into J13
  (R- R+ L+ L-).
Line-out feeds (the + legs to C3 / C2), bottom layer, straight from the DFM's through-hole pads D6 / D5,
  crossing under the corridor at right angles, then a via up to the capacitor pad.
Line in (AUDIO_IN_L/R), top layer, 1.0 mm apart: bank D (D1/D2) out to the east, north of the bank, west along
  y 19.2 / 20.2 to R2 / R1, plus short stubs to the DNP shunts R12 / R11. Digital nets cross it on the bottom layer only
  near the bank, at right angles.
USB D+/D-, bottom layer, 0.5 mm pitch: bank B (B9/B10) north-west, then straight north under the module into J7
  pins 5/6.

Keep-out rectangles for route_v9.py are exported as KEEPOUTS (board mm, top-left origin).

usage: preroute_v9.py placed.kicad_pcb out.kicad_pcb
"""
import sys
import pcbnew

OFF = 30.0
mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x + OFF), mm(y + OFF))
F, Bk = pcbnew.F_Cu, pcbnew.B_Cu
W = 0.25

# corridor geometry (board mm)
Y_RM, Y_RP, Y_LP, Y_LM = 27.0, 27.5, 28.5, 29.0          # westward run
X_RM, X_RP, X_LP, X_LM = 27.5, 28.0, 29.0, 29.5          # southward run
VIA_X = 26.6                                              # line-out feed vias, west of the corridor

KEEPOUTS = [  # (name, layer, x0, y0, x1, y1): nothing else may be autorouted here
    ("audio_h_F", "F.Cu", 27.0, 26.4, 65.2, 29.6),
    ("audio_v_F", "F.Cu", 26.9, 26.4, 30.1, 58.6),
    ("audio_j13_F", "F.Cu", 6.5, 46.8, 30.1, 58.6),
    ("audio_v_B", "B.Cu", 26.9, 33.5, 30.1, 58.6),
    ("audio_j13_B", "B.Cu", 6.5, 46.8, 30.1, 58.6),
    ("ain_F", "F.Cu", 25.4, 17.4, 66.6, 20.9),
    ("ain_bank_F", "F.Cu", 64.3, 20.9, 66.6, 23.4),
    ("ain_w_F", "F.Cu", 23.0, 17.4, 27.7, 26.0),
    ("ain_B", "B.Cu", 25.4, 17.4, 57.0, 20.9),
    ("usb_B", "B.Cu", 101.8, 11.5, 103.3, 41.0),
    ("usb_diag_B", "B.Cu", 101.8, 39.6, 106.2, 42.5),
]


def run(IN, OUT):
    b = pcbnew.LoadBoard(IN)
    fps = {f.GetReference(): f for f in b.GetFootprints()}

    def pad(ref, num):
        p = next(p for p in fps[ref].Pads() if p.GetNumber() == num)
        x, y = (pcbnew.ToMM(v) - OFF for v in p.GetPosition())
        return round(x, 4), round(y, 4)

    def path(net, pts, layer, w=W):
        n = b.FindNet(net)
        assert n is not None, net
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(n); t.SetLocked(True)
            b.Add(t)

    def via(net, x, y):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(V(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetLayerPair(F, Bk)
        v.SetNet(b.FindNet(net)); v.SetLocked(True)
        b.Add(v)

    # --- DFM bank D pads (D4 L-, D5 L+, D6 R+, D7 R-) and J13 (1 R-, 2 R+, 3 L+, 4 L-)
    rm, rp, lp, lm = pad("U1", "D7"), pad("U1", "D6"), pad("U1", "D5"), pad("U1", "D4")
    j1, j2, j3, j4 = (pad("J13", n) for n in "1234")
    assert abs(rm[0] - rp[0]) < 1e-3 and abs(lp[0] - lm[0]) < 1e-3 and rm[0] < lp[0], (rm, rp, lp, lm)

    # series resistors, one per terminal row: pin 2 (east) = module side, pin 1 (west) = terminal side
    s1, s2, s3, s4 = (pad(r, "2") for r in ("R7", "R8", "R9", "R10"))
    t1, t2, t3, t4 = (pad(r, "1") for r in ("R7", "R8", "R9", "R10"))
    assert all(abs(s[1] - j[1]) < 1e-3 for s, j in ((s1, j1), (s2, j2), (s3, j3), (s4, j4))), "R7-R10 must sit on the J13 rows"
    XJ = s1[0] + 3.6                                          # where the + / - legs split towards their own row

    # R pair leaves bank D to the west (left column), L pair leaves down / east (right column) and passes underneath
    path("AUDIO_OUT_R-", [rm, (rm[0] - 1.15, rm[1]), (rm[0] - 1.15, Y_RM), (X_RM, Y_RM), (X_RM, j1[1]), s1], F)
    path("AUDIO_OUT_R+", [rp, (rp[0], Y_RP), (X_RP, Y_RP), (X_RP, j1[1] + 0.5), (XJ, j1[1] + 0.5),
                          (XJ - (j2[1] - j1[1] - 0.5), j2[1]), s2], F)
    path("AUDIO_OUT_L+", [lp, (lp[0], Y_LP), (X_LP, Y_LP), (X_LP, j3[1]), s3], F)
    path("AUDIO_OUT_L-", [lm, (lm[0] + 0.965, lm[1]), (lm[0] + 0.965, Y_LM), (X_LM, Y_LM), (X_LM, j3[1] + 0.5),
                          (XJ, j3[1] + 0.5), (XJ - (j4[1] - j3[1] - 0.5), j4[1]), s4], F)
    for net, a, j in (("DIFF_OUT_R-", t1, j1), ("DIFF_OUT_R+", t2, j2), ("DIFF_OUT_L+", t3, j3), ("DIFF_OUT_L-", t4, j4)):
        path(net, [a, j], F)

    # --- line-out feeds: + legs from the bottom side of the DFM pads to C3 (R) / C2 (L) pin 1
    c3, c2 = pad("C3", "1"), pad("C2", "1")
    path("AUDIO_OUT_R+", [rp, (rp[0], 31.0), (VIA_X + 2.0, 31.0), (VIA_X, c3[1])], Bk)
    via("AUDIO_OUT_R+", VIA_X, c3[1]); path("AUDIO_OUT_R+", [(VIA_X, c3[1]), c3], F)
    path("AUDIO_OUT_L+", [lp, (lp[0], 32.5), (31.5, 32.5), (31.5, c2[1] - 2.0), (29.5, c2[1]), (VIA_X, c2[1])], Bk)
    via("AUDIO_OUT_L+", VIA_X, c2[1]); path("AUDIO_OUT_L+", [(VIA_X, c2[1]), c2], F)

    # --- line in: D1 (L) / D2 (R) -> R1 / R2 pin 2 (+ stubs to R11 / R12), top layer
    il, ir = pad("U1", "D1"), pad("U1", "D2")
    r1, r2, r11, r12 = pad("R1", "2"), pad("R2", "2"), pad("R11", "1"), pad("R12", "1")
    assert abs(r1[0] - r2[0]) < 1e-3 and r12[1] < r2[1] < r1[1] < r11[1] and il[1] < ir[1]
    Y_IR, Y_IL, X_IR, X_IL = 19.2, 20.2, 26.0, 27.0
    path("AUDIO_IN_R", [ir, (ir[0] + 2.26, ir[1]), (ir[0] + 2.26, Y_IR), (X_IR, Y_IR), (X_IR, r2[1]), r2], F)
    path("AUDIO_IN_L", [il, (il[0] + 1.26, il[1]), (il[0] + 1.26, Y_IL), (X_IL, Y_IL), (X_IL, r1[1]), r1], F)
    path("AUDIO_IN_R", [r2, (r2[0], r2[1] - 1.2), (r12[0], r2[1] - 1.2), r12], F)
    path("AUDIO_IN_L", [r1, (r1[0], r1[1] + 1.2), (r11[0], r1[1] + 1.2), r11], F)

    # --- USB pair: B9 (D+) / B10 (D-) -> J7 pin 5 (D+) / pin 6 (D-), bottom layer
    dp, dm, j5, j6, j4p = pad("U1", "B9"), pad("U1", "B10"), pad("J7", "5"), pad("J7", "6"), pad("J7", "4")
    assert abs(j5[0] - j6[0]) < 1e-3 and j5[1] < j6[1] and j6[0] < dp[0] < dm[0]
    xp, xm = j6[0] - 0.25, j6[0] + 0.25                       # pair centred on the J7 pin column
    xg = (j4p[0] + j6[0]) / 2                                 # D+ slips between pins 4 and 6 to reach pin 5
    # both legs rise 0.6 mm off their pads, then run north-west at 45 degrees onto the column (parallel, 0.9 mm apart)
    path("D30_USB_DP", [dp, (dp[0], dp[1] - 0.6), (xp, dp[1] - 0.6 - abs(dp[0] - xp)), (xp, j6[1] + 2.4),
                        (xg, j6[1] + 2.4 - (xp - xg)), (xg, j5[1] + (j5[0] - xg)), j5], Bk)
    path("D29_USB_DM", [dm, (dm[0], dm[1] - 0.6), (xm, dm[1] - 0.6 - abs(dm[0] - xm)), (xm, j6[1] + 0.6), j6], Bk)

    pcbnew.SaveBoard(OUT, b)
    print("pre-routed:", sum(1 for t in b.GetTracks() if t.IsLocked()), "locked items")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
