"""D8: submit() calls _results() and go(S.DONE) outside its try/except (supervisor.py:210-214). DONE is allowed only
from TRANSFER, SAFE_TO_OPEN and MEASURE (supervisor.py:47-63), but check_recipe accepts recipes that end in a purge or
in a heat step to <= open_below_C (100 C). Such a recipe raises an uncaught RuntimeError: no safe stop, the heater
request stays on, no fault is recorded or awaits acknowledgement, the record has no stop document, and every later
submit raises too (state is not IDLE)."""
from dcommon import *
import json, traceback

recipe = {"recipe_format": "cntctl-recipe/0.1", "name": "low-temp-bake", "author": "person:sterling-baird",
          "sample": {"substrate_id": "SUB-0001", "from_station": "magazine-in", "to_station": "furnace-boat"},
          "steps": [{"kind": "load", "from": "magazine-in", "to": "furnace-boat"},
                    {"kind": "purge", "gases": {"ar_sccm": 1000, "h2_sccm": 0, "c2h4_sccm": 0}, "until": {"tube_volumes": 6}},
                    {"kind": "heat", "setpoint_C": 90, "ramp_C_per_min": 10,
                     "gases": {"ar_sccm": 200, "h2_sccm": 0, "c2h4_sccm": 0}, "until": {"within_C": 3, "for_s": 60}}]}
print("envelope violations:", [str(v) for v in ENV.check_recipe(recipe, attended_by=PERSON)])
sup = make_sup("d8")
w = sup.inst.world
try:
    res = sup.submit(recipe, attended_by=PERSON)
    print("returned", res)
except Exception as e:
    print("submit raised:", type(e).__name__, e)
print(f"after: supervisor state={sup.state.value}, awaiting_ack={sup.awaiting_ack}, requested={sup._req} "
      f"(heat, flam, purge_close); world heater_enable={w.outputs['heater_enable']}, furnace setpoint={w.T_sp} C")
docs = [json.loads(l)[0] for l in open(sup.rec.dir / "documents.jsonl")]
print("record has a stop document:", "stop" in docs, "| summary.json exists:", (sup.rec.dir / "summary.json").exists())
try:
    sup.inst.world.new_substrate("SUB-0002")
    sup.submit(BASELINE, attended_by=PERSON)
except Exception as e:
    print("next submit raised:", type(e).__name__, e)
