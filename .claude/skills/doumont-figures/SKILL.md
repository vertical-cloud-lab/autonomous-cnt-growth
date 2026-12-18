---
name: doumont-figures
description: Make or replot figures, slides and narrated-video visuals the way Sterling's talks do, through Jean-luc Doumont's principles (Trees, Maps, and Theorems) - one message per figure stated as a full-sentence title, direct labels instead of legends, minimal ink, sizes readable on a screen, and every figure tied to what is physically happening. Use for any figure, slide, chart or video frame meant for people.
---

# Figures and slides, Doumont-style

Ported 2026-12-12 from byu-finances' `talk-deck` skill (Sterling's MRS Fall 2026 talk). Those rules were measured from
the slide XML of his own 13 hand-made talk decks and read through Doumont's *Trees, Maps, and Theorems*. Where his
habits break Doumont's lens, follow Doumont.

## One message, stated
- Each figure or slide makes **one claim**, written as a full-sentence title (median about 12 words, never over 19,
  at most two lines). For example, "The preheat tube gives 0.9 s, short of the 1 s target", not "Residence time".
- Give the number with its unit and uncertainty where it matters (for example "2.1 ± 0.3 MPa"). Use correct SI units
  and symbols.
- If a figure needs a paragraph to explain, split it or redraw it.

## Plot so the eye finds the message
- **Label lines and regions directly** at their ends. No legend boxes. Use at most one emphasis color; everything
  else is gray. Use a colorblind-safe palette.
- **Remove what carries no information:** gridlines (or keep them very light), box frames, the top and right spines,
  repeated tick labels, 3-D effects and shadows.
- **Choose the comparison the reader must make,** and put those items next to each other on a shared axis.
  Mark thresholds and requirements as labeled reference lines ("REQ-310: 45 min").
- Re-render figures at their display size (for slides, 3600 × 1550 px for an 1800 × 775 box), never shrink a
  big plot. At 1080p, titles are about 64 px and every other text is at least 48 px.
- **Crop to the content and keep the subject whole.** Never cut off part of the instrument, a label or an axis. Check
  every frame at full size before publishing.

## Tie each figure to the physical thing
- Pair every plot with what it describes: a close-up of the part, a render or animation of the process step, or a
  photo, side by side or in sequence. A viewer should know what is happening physically, where, and with which tool.
- Name the tools, instruments and parts on screen (for example "Agilent IDP-3 scroll pump", "HeatWave 1 in. button
  heater").
- Tag every visual in the bottom-left corner, in gray: REAL (photo or measurement), RENDER (CAD) or SIMULATED (model).

## Words
- Never put on screen what the narrator says, and never have the narrator read the title.
- Body text, if any, is 0 to 12 words, never over 30, with no bullets.
- **Write plainly.** Use concrete subjects and verbs, and no jargon a mechanical engineer outside the field would
  stumble on. Never write phrases like "sits near the edge of tolerance"; say what the number is and what it's
  compared with ("0.024 mm off, against a 0.025 mm limit").
- **Tone:** no hype and no pile of caveats. State a needed caveat once, plainly. Tell a lesson as "what went wrong
  → what we changed → it works now".
- **Recount every number from its source** before it goes on screen or into narration.
