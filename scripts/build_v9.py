"""Build the v3.4 board end to end (KiCad 10 + Freerouting CLI 2.6):

  design_v9.py -> gen_sch_v9.py (schematic + adapter map) -> gen_pcb_v9.py (placement) -> preroute_v9.py (locked
  audio / USB routes) -> route_v9.py (Freerouting) -> stitch_v9.py (GND stitching) -> kicad-cli ERC / DRC / PDF.

usage: python build_v9.py OUT_DIR FREEROUTING_CLI     (run with KiCad's own python.exe)
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, FR = os.path.abspath(sys.argv[1]), sys.argv[2]
KICAD_BIN = os.environ.get("KICAD_BIN", "C:/Program Files/KiCad/10.0/bin")
PY, CLI = os.path.join(KICAD_BIN, "python.exe"), os.path.join(KICAD_BIN, "kicad-cli.exe")
NAME = "DFM_Carrier_v3_4"
os.makedirs(OUT, exist_ok=True)
for f in ("fp-lib-table", "sym-lib-table"):
    shutil.copy(os.path.join(HERE, "..", f), OUT)
if not os.path.exists(os.path.join(OUT, "lib")):
    shutil.copytree(os.path.join(HERE, "..", "lib"), os.path.join(OUT, "lib"))
for ext in (".kicad_pro", ".kicad_dru"):                 # project settings + custom DRC rules
    src = os.path.join(HERE, "..", NAME + ext)
    if os.path.abspath(os.path.dirname(src)) != OUT:
        shutil.copy(src, OUT)
o = lambda f: os.path.join(OUT, f)


def run(*args):
    print(">", " ".join(os.path.basename(a) if i < 2 else a for i, a in enumerate(args)))
    r = subprocess.run(args, cwd=HERE, capture_output=True, text=True)
    out = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "image handler" not in l)
    print(out[-3000:])
    if r.returncode:
        sys.exit(f"step failed: {args[1]}")


run(PY, "design_v9.py")
run(PY, "gen_sch_v9.py", o(f"{NAME}.kicad_sch"))
run(PY, "gen_pcb_v9.py", o("sch_uuids_v9.json"), o("placed.kicad_pcb"))
run(PY, "preroute_v9.py", o("placed.kicad_pcb"), o("prerouted.kicad_pcb"))
run(PY, "route_v9.py", o("prerouted.kicad_pcb"), o("routed.kicad_pcb"), FR, "100")
run(PY, "stitch_v9.py", o("routed.kicad_pcb"), o(f"{NAME}.kicad_pcb"))
run(CLI, "sch", "erc", "-o", o("erc.rpt"), o(f"{NAME}.kicad_sch"))
run(CLI, "pcb", "drc", "--schematic-parity", "-o", o("drc.rpt"), o(f"{NAME}.kicad_pcb"))
run(CLI, "sch", "export", "pdf", "-o", o("schematic.pdf"), o(f"{NAME}.kicad_sch"))
run(PY, "net_report_v9.py", o(f"{NAME}.kicad_pcb"), o("net_report.csv"))
for side in ("top", "bottom"):
    run(CLI, "pcb", "render", "--side", side, "--width", "1800", "--height", "1150", "--zoom", "1.45", "--quality", "high",
        "-o", o(f"preview_{side}.png"), o(f"{NAME}.kicad_pcb"))
