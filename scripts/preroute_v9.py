"""Hand-route (and lock) the critical nets on the placed v3.4 board before autorouting the rest.

Audio outputs, top layer, 0.25 mm traces at 0.5 mm pitch inside a pair, 1.0 mm between the R and L pairs:
  DFM bank D -> west along y 27..29 -> down the corridor at x 27.5..29.5 -> west into J13 (R- R+ L+ L-).
Line-out feeds (the + legs to C3 / C2), bottom layer, straight from the DFM's through-hole pads D6 / D5,
  crossing under the corridor at right angles, then a via up to the capacitor pad.
USB D+/D-, bottom layer, 0.5 mm pitch: bank B (B9/B10) straight north under the module into J7 pins 5/6.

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
    ("usb_B", "B.Cu", 103.3, 11.5, 106.2, 42.3),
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

    # R pair leaves bank D to the west (left column), L pair leaves down / east (right column) and passes underneath
    path("AUDIO_OUT_R-", [rm, (rm[0] - 1.15, rm[1]), (rm[0] - 1.15, Y_RM), (X_RM, Y_RM), (X_RM, j1[1]), j1], F)
    path("AUDIO_OUT_R+", [rp, (rp[0], Y_RP), (X_RP, Y_RP), (X_RP, j1[1] + 0.5), (10.0, j1[1] + 0.5), (10.0 - (j2[1] - j1[1] - 0.5), j2[1]), j2], F)
    path("AUDIO_OUT_L+", [lp, (lp[0], Y_LP), (X_LP, Y_LP), (X_LP, j3[1]), j3], F)
    path("AUDIO_OUT_L-", [lm, (lm[0] + 0.965, lm[1]), (lm[0] + 0.965, Y_LM), (X_LM, Y_LM), (X_LM, j3[1] + 0.5),
                          (10.0, j3[1] + 0.5), (10.0 - (j4[1] - j3[1] - 0.5), j4[1]), j4], F)

    # --- line-out feeds: + legs from the bottom side of the DFM pads to C3 (R) / C2 (L) pin 1
    c3, c2 = pad("C3", "1"), pad("C2", "1")
    path("AUDIO_OUT_R+", [rp, (rp[0], 31.0), (VIA_X + 2.0, 31.0), (VIA_X, c3[1])], Bk)
    via("AUDIO_OUT_R+", VIA_X, c3[1]); path("AUDIO_OUT_R+", [(VIA_X, c3[1]), c3], F)
    path("AUDIO_OUT_L+", [lp, (lp[0], 32.5), (31.5, 32.5), (31.5, c2[1] - 2.0), (29.5, c2[1]), (VIA_X, c2[1])], Bk)
    via("AUDIO_OUT_L+", VIA_X, c2[1]); path("AUDIO_OUT_L+", [(VIA_X, c2[1]), c2], F)

    # --- USB HS pair: B9 (D+) / B10 (D-) -> J7 pin 5 (D+) / pin 6 (D-), bottom layer
    dp, dm, j5, j6, j4p = pad("U1", "B9"), pad("U1", "B10"), pad("J7", "5"), pad("J7", "6"), pad("J7", "4")
    assert abs(j5[0] - j6[0]) < 1e-3 and j5[1] < j6[1]
    xp, xm = j6[0] - 0.25, j6[0] + 0.25                       # pair centred on the J7 pin column
    xg = (j4p[0] + j6[0]) / 2                                 # D+ slips between pins 4 and 6 to reach pin 5
    path("D30_USB_DP", [dp, (dp[0], dp[1] - 0.6), (xp, dp[1] - 0.6 - (xp - dp[0])), (xp, j6[1] + 2.4),
                        (xg, j6[1] + 2.4 - (xp - xg)), (xg, j5[1] + (j5[0] - xg)), j5], Bk)
    path("D29_USB_DM", [dm, (dm[0], dm[1] - 0.6), (xm, dm[1] - 0.6 - (dm[0] - xm)), (xm, j6[1] + 0.6), j6], Bk)

    pcbnew.SaveBoard(OUT, b)
    print("pre-routed:", sum(1 for t in b.GetTracks() if t.IsLocked()), "locked items")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
