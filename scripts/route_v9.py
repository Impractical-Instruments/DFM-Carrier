"""Autoroute the v3.4 board with Freerouting.

  in.kicad_pcb (placed, with any locked pre-routes) -> DSN (+ net classes, keep-outs) -> Freerouting -> SES -> out.kicad_pcb

Freerouting classes (DSN units: um):
  sig    0.25 mm / 0.2 mm clearance       digital signals
  quiet  0.25 mm / 0.5 mm clearance       analog inputs (A0..A13, DACs) and the line-in nets
  audio  0.25 mm / 0.5 mm clearance       differential outputs and the line-out nets
  pwr    0.6 mm                           VIN_IN, VIN
  rail   0.4 mm                           3V3_D, 3V3_A
  gnd    0.5 mm                           GND (the planes are dropped so GND is routed too; pours are added on top)

usage: route_v9.py in.kicad_pcb out.kicad_pcb FREEROUTING_CLI [passes]
"""
import os, re, subprocess, sys
import pcbnew
from preroute_v9 import KEEPOUTS
from design_v9 import BOARD_W, BOARD_H

IN, OUT, FR = sys.argv[1:4]
PASSES = sys.argv[4] if len(sys.argv) > 4 else "100"
base = os.path.splitext(OUT)[0]
dsn, ses = base + ".dsn", base + ".ses"

AUDIO = {"AUDIO_OUT_L+", "AUDIO_OUT_L-", "AUDIO_OUT_R+", "AUDIO_OUT_R-", "LO_L", "LO_R", "LINE_OUT_L", "LINE_OUT_R",
         "DIFF_OUT_L+", "DIFF_OUT_L-", "DIFF_OUT_R+", "DIFF_OUT_R-"}
QUIET_FIXED = {"AUDIO_IN_L", "AUDIO_IN_R", "LINE_IN_L", "LINE_IN_R"}
PWR, RAIL, GND = {"VIN_IN", "VIN"}, {"3V3_D", "3V3_A"}, {"GND"}

LOCK = AUDIO - {"LO_L", "LO_R", "LINE_OUT_L", "LINE_OUT_R"} | {"D30_USB_DP", "D29_USB_DM", "AUDIO_IN_L", "AUDIO_IN_R"}   # pre-routed


def postdsn(t):
    t = re.sub(r'\s*\(plane GND \(polygon [FB]\.Cu 0[^)]*\)\)', '', t)
    m = re.search(r'\(class kicad_default ([\s\S]*?)\n\s*\(circuit[\s\S]*?\n    \)\n', t)
    nets = [n.strip('"') for n in m.group(1).split() if n != '""']
    qd = lambda n: f'"{n}"' if re.search(r'[-\s]', n) else n
    quiet = [n for n in nets if n in QUIET_FIXED or re.match(r'D\d+_A\d+', n)]
    groups = {"audio": [n for n in nets if n in AUDIO], "quiet": quiet, "pwr": [n for n in nets if n in PWR],
              "rail": [n for n in nets if n in RAIL], "gnd": [n for n in nets if n in GND]}
    used = set().union(*groups.values())
    groups["sig"] = [n for n in nets if n not in used]
    rules = {"sig": (250, 200), "quiet": (250, 500), "audio": (250, 500), "pwr": (600, 250), "rail": (400, 200), "gnd": (500, 200)}
    new = ""
    for name, members in groups.items():
        if not members:
            continue
        w, c = rules[name]
        new += (f"    (class {name} {' '.join(qd(n) for n in members)}\n      (circuit\n        (use_via \"Via[0-1]_600:300_um\")\n      )\n"
                f"      (rule\n        (width {w})\n        (clearance {c})\n      )\n    )\n")
    t = t[:m.start()] + new.lstrip() + t[m.end():]
    if KEEPOUTS:
        ko = "".join(f'    (keepout "{n}" (rect {l} {(x0 + 30) * 1000:.0f} {-(y1 + 30) * 1000:.0f} {(x1 + 30) * 1000:.0f} {-(y0 + 30) * 1000:.0f}))\n'
                     for n, l, x0, y0, x1, y1 in KEEPOUTS)
        i = t.index("    (boundary")
        t = t[:i] + ko + t[i:]
    # keep the router 0.6 mm inside the board edge (copper-to-edge 0.5 mm)
    x1, y1 = (30 + BOARD_W) * 1000, (30 + BOARD_H) * 1000
    t, n = re.subn(rf'\(path pcb 0\s+{x1:.0f} -{y1:.0f}\s+30000 -{y1:.0f}\s+30000 -30000\s+{x1:.0f} -30000\s+{x1:.0f} -{y1:.0f}\)',
                   f'(path pcb 0  {x1 - 600:.0f} -{y1 - 600:.0f}  30600 -{y1 - 600:.0f}  30600 -30600  {x1 - 600:.0f} -30600  {x1 - 600:.0f} -{y1 - 600:.0f})', t)
    assert n == 1, "board boundary not found in the DSN"
    return t, {k: len(v) for k, v in groups.items()}


b = pcbnew.LoadBoard(IN)
assert pcbnew.ExportSpecctraDSN(b, dsn)
t, counts = postdsn(open(dsn).read())
open(dsn, "w").write(t)
print("classes:", counts)
r = subprocess.run([FR, "-de", dsn, "-do", ses, "-mp", PASSES], capture_output=True, text=True)
tail = (r.stdout + r.stderr).strip().splitlines()[-8:]
print("\n".join(tail))
assert os.path.exists(ses), "no SES written"
b = pcbnew.LoadBoard(IN)
assert pcbnew.ImportSpecctraSES(b, ses)
narrow = 0
for tr in b.GetTracks():                      # the SES import rebuilds every track: re-lock the hand routes
    if tr.GetNetname() in LOCK:
        tr.SetLocked(True)
    if tr.GetClass() == "PCB_TRACK" and tr.GetWidth() < pcbnew.FromMM(0.2):
        tr.SetWidth(pcbnew.FromMM(0.2)); narrow += 1  # Freerouting necks down beside the DFM pads; 0.2 still clears
print("necked-down segments widened to 0.2 mm:", narrow)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT, b)
print("routed ->", OUT)
