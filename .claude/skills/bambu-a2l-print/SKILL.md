---
name: bambu-a2l-print
description: The user's 3D printer is a Bambu Lab A2L Combo (330 x 320 x 325 mm, AMS Lite, 0.4 nozzle, PLA). Use for every task about 3D printing, print files, STL/3MF, slicing settings, plate layout, print time or filament cost, party favours (توزيعات), or turning an image or model into a printable part, even when the user does not name the printer.
---

# Bambu Lab A2L Combo: printer profile and design rules

The user asked for this printer to be the default in all their print tasks. Design, lay out and quote for it without asking which printer. Reply in the user's language (they write Arabic).

## Printer

| Item | Value | Status |
|---|---|---|
| Build volume | 330 x 320 x 325 mm | press and shop listings |
| Hotend / bed | 300 °C / 80 °C max | shop listing |
| Speed / acceleration | 500 mm/s, 10,000 mm/s² max | shop listing |
| Flow | 28 mm³/s max with PLA Basic | shop listing |
| Frame | open, moving bed; reviews mention vibration | reviews |
| Multicolour | AMS Lite, 4 spools | shop listing |
| AMS exclusion zone, change time, purge weight | unknown | check in Bambu Studio |

Nothing here was read on bambulab.com. `reference/a2l_research.json` has the source and confidence of each value. The user's own readings from the printer or from Bambu Studio always win: update this file with them.

## Default settings for thin-walled boxes (PLA, 0.4 nozzle)

- Layer 0.24 mm, first layer 0.20 mm.
- 2 walls, inner and outer line width **0.6 mm**, so a wall is 1.2 mm. Wall generator: Arachne.
- 4 top and 4 bottom layers, 50% gyroid (it only reaches knobs and handles), no supports, no brim, seam aligned.
- 220 °C nozzle, 60 °C bed, fan 80 to 100% after the first layer.

Why two wide lines: with three 0.42 mm lines, a raised pattern cuts the middle line into about 190 short pieces a layer. Slicing the same decorated box took 77 minutes with three lines and 42 minutes with two, and used 25.3 g in place of 28.1 g.

## Design rules

- Walls 1.2 mm, floor 1.0 mm. If the outside has a raised pattern (0.45 mm), sink the same pattern into the inside, so the wall keeps one thickness.
- Outside slopes up to 45°, insides of domes up to 55°, flat bridges up to about 9 mm. Then nothing needs supports.
- Engraved text: strokes at least 0.7 mm wide, 0.4 mm deep. Keep it at least 2 mm from the edge of the base, and look at the sliced first layer: letters that reach the edge break the outline.
- Lift-off lids: 0.3 mm gap a side. Twist threads: 0.35 mm a side, 45° flanks.
- Lock a round lid with tabs that turn under the rim (0.95 mm deep, five gaps of 30°). Do not use rigid click beads on a closed ring: a fit simulation gave about 420 N to close.
- One-piece lid with a handle (what the user prefers over a snap-in handle): print it standing on its rim, handle up. Under the lid put a lip ring and ribs at most 12 mm apart, two of them under the edges of the handle's feet, then one 0.24 mm layer of 1.2 mm beams across the ribs. The slicer may run the first ceiling layer along the ribs, 44 mm through the air, so ribs alone are not enough. Check the toolpaths, not just the overhang angles.
- Handle on such a lid: a hollow tube with 1.2 mm walls (with a solid one the whole lid took about 20% longer to print), round up to 52° from upright and then a flat bridge of 9 mm. Chamfer the feet 2.4 mm where they meet the lid.
- Only if a handle has to be a separate part: split the clip legs so they can spring (slot 4.2 mm, neck 3.6 mm with a 1.8 mm slit that runs 8 mm up, hooks 0.7 mm, about 16 N to push in by simulation), and print it flat, so the layers run along the arch.
- Printed surfaces land from 0.05 mm short to 0.1 mm proud. Every fit has to work across that range.
- Favours reach children. A loose part should not fit the small-parts cylinder (31.7 mm wide, 57 mm deep). If it does, make it bigger or say that it must be glued.
- Leave at least 2 mm between parts and 1.5 mm to the bed edge.
- Colours: `reference/bambu_pla_colours.json` lists 68 Bambu PLA colours (matte, basic, silk+) with Arabic names and hex codes, from a community table, so treat the codes as approximate.

## Always

1. Slice before quoting grams or hours, and say the figures are estimates until Bambu Studio confirms them. `reference/a2l_pla_0.24_two_wide_walls.ini` is a PrusaSlicer profile that imitates this printer: `prusa-slicer --export-gcode --load PROFILE.ini part.stl`.
2. Check that each part is watertight, one piece, and sits flat at z = 0, and that lids open and close without parts overlapping.
3. Offer a trial plate with one of each part before a full plate.
4. For favours: sweets stay wrapped, since food contact of finished prints is not confirmed. PLA softens near 55 to 60 °C, so an incense-burner shape must never hold charcoal, a candle or burning incense, and the part should say so. The strength figures come from simulation: say so, and suggest that someone qualified checks the design before it is handed out.
