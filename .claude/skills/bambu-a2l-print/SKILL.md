---
name: bambu-a2l-print
description: The user's 3D printer is a Bambu Lab A2L Combo (330 x 320 x 325 mm, AMS Lite, 0.4 nozzle, PLA). Use for every task about 3D printing, print files, STL/3MF, slicing settings, plate layout, print time or filament cost, party favours (توزيعات), or turning an image or model into a printable part, even when the user does not name the printer.
---

# Bambu Lab A2L Combo: printer profile and design rules

The user asked for this printer to be the default in all their print tasks. Design, lay out and quote for it without asking which printer. Reply in the user's language (they write Arabic).

## Printer

| Item | Value | Status |
|---|---|---|
| Build volume | 330 x 320 x 325 mm, no excluded corner | Bambu Studio 2.9.2 profile |
| Hotend / bed | 300 °C / 80 °C max | shop listing |
| Speed / acceleration | 500 mm/s; profile limits X to 6,000 mm/s² | Bambu Studio 2.9.2 profile |
| Flow | 28 mm³/s max with PLA Basic | shop listing |
| Frame | open, moving bed; reviews mention vibration | reviews |
| Multicolour | AMS Lite, 4 spools | shop listing |
| One colour change | about 1.4 minutes and 0.36 g (0.7 flush multiplier) | sliced in Bambu Studio 2.9.2 |
| Start of a print | about 7 minutes | sliced in Bambu Studio 2.9.2 |
| PLA Matte / Basic / Silk+ density | 1.32 / 1.26 / 1.27 g/cm³ | Bambu Studio 2.9.2 profile |

The program's own default for this printer is 0.20mm Standard: classic walls 0.42/0.45 mm, 15% grid, supports off, prime tower on. A plain STL is printed with that, not with the settings below, so give the user a project 3MF (see below).

Nothing here was read on bambulab.com. `reference/a2l_research.json` has the source and confidence of each value. The user's own readings from the printer or from Bambu Studio always win: update this file with them.

## Default settings for thin-walled boxes (PLA, 0.4 nozzle)

- Layer 0.24 mm, first layer 0.20 mm.
- 2 walls, inner and outer line width **0.6 mm**, so a wall is 1.2 mm. Wall generator: Arachne.
- Start from the preset 0.24mm Standard @BBL A2L. 4 top and 3 bottom layers, 10% gyroid, no supports, no brim, seam aligned.
- 220 °C nozzle, 55 °C textured PEI plate, fan as in the preset. Prime tower: `prime_volume_mode` Saving.

Why two wide lines: with three 0.42 mm lines, a raised pattern cuts the middle line into about 190 short pieces a layer. Slicing the same decorated box took 77 minutes with three lines and 42 minutes with two, and used 25.3 g in place of 28.1 g.

## Design rules

- **A second colour must be at least 0.9 mm thick** (half sunk in the wall, half proud). Bambu's slicer drops a coloured region thinner than about 0.65 mm: a 0.45 mm inlay showed up in the preview but printed 0.10 g of its 1.06 g. The user saw this on a real print.
- Walls 1.2 mm, floor 1.0 mm. If the outside has a raised pattern (0.45 mm), sink the same pattern into the inside, so the wall keeps one thickness.
- Outside slopes up to 45°. Close a dome's inside with a cone of 50° from upright that ends in a point, never with a flat ceiling, and give windows pointed tops. Flat bridges stay under about 3 mm. Then nothing needs supports. Test it: slice once with automatic supports switched on; the support weight must be 0 g.
- Engraved text: strokes at least 0.7 mm wide, 0.4 mm deep. Keep it at least 2 mm from the edge of the base, and look at the sliced first layer: letters that reach the edge break the outline.
- Lift-off lids: 0.3 mm gap a side. Twist threads: 0.35 mm a side, 45° flanks.
- Lock a round lid with tabs that turn under the rim (0.95 mm deep, five gaps of 30°). Do not use rigid click beads on a closed ring: a fit simulation gave about 420 N to close.
- Lid with a handle: one solid body (the user asked twice for this). The lid is a solid disc with a flat underside on the bed and a round groove for the rim of the box; 10% infill keeps it light. The handle starts deep inside the disc and leaves it with wide round feet, solid, round outside, and inside up to 52° from upright and then 3 mm flat. No hollow handle, no thin roof over ribs, no snap-in handle. In simulation it held 9 kg of pull with a factor of 3.
- Only if a handle has to be a separate part: split the clip legs so they can spring (slot 4.2 mm, neck 3.6 mm with a 1.8 mm slit that runs 8 mm up, hooks 0.7 mm, about 16 N to push in by simulation), and print it flat, so the layers run along the arch.
- Printed surfaces land from 0.05 mm short to 0.1 mm proud. Every fit has to work across that range.
- Favours reach children. A loose part should not fit the small-parts cylinder (31.7 mm wide, 57 mm deep). If it does, make it bigger or say that it must be glued.
- Leave at least 2 mm between parts and 1.5 mm to the bed edge.
- **Colour changes depend on height, not on the number of copies**: one change per layer that holds both colours. One decorated set took 3 h 31 and 63 g for a 26 g part; ten sets on one plate took 12 h 58 and 299 g, so 30 g a set. Always offer a plate with many sets, and keep parts of different colours on separate plates, where they need no change at all.
- Prime tower: the default was 32 x 32 mm and 10 g for one set; Saving mode made it 20 x 18 mm and 3.6 g. If white looks tinted, raise the flush multiplier from 0.7 to 1.
- Colours: `reference/bambu_pla_colours.json` lists 68 Bambu PLA colours (matte, basic, silk+) with Arabic names and hex codes, from a community table, so treat the codes as approximate.

## Always

1. Slice before quoting grams or hours, with the real Bambu Studio if it can be had (the Linux AppImage from its GitHub releases runs in a container, on the command line and, under Xvfb, with its window). Read the G-code for each spool's grams and the size of the tower, and compare the second colour's grams with the volume of its part. `reference/a2l_pla_0.24_two_wide_walls.ini` is a PrusaSlicer stand-in: it does not drop thin coloured regions, so it cannot find that fault.
   Give a **project 3MF** with the settings inside, and tell the user to choose Open as project. `reference/bambu_project_3mf.py` writes one. Each object's meshes need their own file under `3D/Objects/` with UUIDs; the command line accepts a simpler file, but the window answers "does not contain any geometry data". Take `project_settings.config` from any project saved for this printer.
2. Check that each part is watertight, one piece, and sits flat at z = 0, and that lids open and close without parts overlapping.
3. Offer a trial plate with one of each part before a full plate.
4. For favours: sweets stay wrapped, since food contact of finished prints is not confirmed. PLA softens near 55 to 60 °C, so an incense-burner shape must never hold charcoal, a candle or burning incense, and the part should say so. The strength figures come from simulation: say so, and suggest that someone qualified checks the design before it is handed out.
