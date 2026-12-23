# Media sources: design/growth/build/img

`step01.png` to `step19.png` are **Renders** made by `build/make_build_doc.py` (with `CNT_VENDOR_CAD=off`) in the PR 40 integration pass
(2026-12-11; commit in `MANIFEST.json`) from the
assembly replay of `build/steps.json`: parts fitted in earlier steps in gray, parts added in the step in
color with their callouts. Not photos; after the first build, photos replace them where clearer.
Hashes in `MANIFEST.json`.

Re-rendered 2026-12-15 at cc3cd6a on `claude/v4-mechanical-fixes` (issue 84, child 2), after the growth model gained the V-groove stands, locator posts, valve rest and hold-down (1:58, 2:21) and the cooling circuit (2:15): step 11 now shows the coil connected to the chiller, and steps 4 to 19 show the new parts. Same script, `CNT_VENDOR_CAD=off`; hashes in `MANIFEST.json`.

Re-rendered 2026-12-23 at dfb809a on `claude/issue-72-20261223-0107` (issue 72, after PR 102): step 3 now stands the LabJack T7's two M4 x 14 screws in the shelf before the T7 goes on (DEC-391), and since the screws sit under the T7, they are named on its label ("B3, H80", the step's `label_with`). Same script, `CNT_VENDOR_CAD=off`; hashes in `MANIFEST.json`.
