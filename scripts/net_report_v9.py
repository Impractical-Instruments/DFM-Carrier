"""Write net_report.csv for a routed board: pads, track width, copper length per layer, vias (same columns as v3.3).
usage: net_report_v9.py board.kicad_pcb out.csv"""
import csv, sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
rows = {}
for f in b.GetFootprints():
    for p in f.Pads():
        n = p.GetNetname()
        if n and not n.startswith("unconnected-"):
            rows.setdefault(n, {"pads": [], "w": set(), "F": 0.0, "B": 0.0, "vias": 0})["pads"].append(f"{f.GetReference()}.{p.GetNumber()}")
for t in b.GetTracks():
    r = rows.get(t.GetNetname())
    if r is None:
        continue
    if t.GetClass() == "PCB_VIA":
        r["vias"] += 1
    else:
        r["w"].add(round(mm(t.GetWidth()), 3))
        r["F" if t.GetLayer() == pcbnew.F_Cu else "B"] += mm(t.GetLength())
key = lambda p: (p.split(".")[0], int(p.split(".")[1]) if p.split(".")[1].isdigit() else 0, p)
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["net", "pads", "width_mm", "top_mm", "bottom_mm", "total_mm", "vias"])
    for n in sorted(rows):
        r = rows[n]
        w.writerow([n, " ".join(sorted(r["pads"], key=key)), "/".join(str(x) for x in sorted(r["w"])) or "-",
                    f"{r['F']:.1f}", f"{r['B']:.1f}", f"{r['F'] + r['B']:.1f}", r["vias"]])
print("wrote", sys.argv[2], len(rows), "nets")
