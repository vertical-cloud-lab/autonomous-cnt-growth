"""econ.add_capital (econ.py:969-985) amortizes every bom/bom.csv module, including 'consumables' (MC1-MC30, LIFE
default 7 years), while build() also charges those items: yearly supplies (_mc_yearly: MC2, MC17-MC26, MC28, MC30),
per-task parts (MT-02/03/05/15/16/19/51 at the operations ranges: MC1, MC3-MC11, MC29) and the spares kit
(_spares_kit: MC12-MC16, MC27)."""
import csv, sys
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT); sys.path.insert(0, ROOT + "/operations/model")
from twin import econ as E
import costs as OC
cap = E.bom_capital("Baseline")["consumables"]
mc = OC.mc_lines()
L = E.build(E.autonomous_activity("cleanroom"))
line = [ln for ln in L.lines if ln.category == "capital" and ln.item.startswith("consumables module")][0]
print(f"BOM 'consumables' module ${cap[0]:,.0f}-{cap[1]:,.0f}, charged as capital: {line.item}: ${line.mid:,.0f} a year")
print(f"the same MC items also charged: yearly supplies ${sum(mc['yearly'])/2:,.0f} a year ({', '.join(mc['yearly_ids'])}); "
      f"one-time spares in the spares kit ${sum(mc['once'])/2:,.0f} ({', '.join(r['id'] for r in mc['once_items'])})")
tot = L.total()[1]
print(f"share of the steady year's total ${tot:,.0f}: {100 * line.mid / tot:.2f} %")
