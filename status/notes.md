# Status notes (written by the modeling session; newest pass first within each piece)

Image names are `<piece>_<pass>.jpg`; `status/index.json` lists every image with its render time (UTC).
Pass numbers are per piece and only order the images; gaps are passes with no saved picture.
Earlier passes have pictures but no written note here. "Measured" = scripted check. "Visual" = read by eye.

## Now
- Working on: the open hair items (back step, right-side streak, sideburn tuft, top front).
- Blocked: nothing. Hair cards are on hold until the four open hair items are settled.

## Milestones
| Milestone | Status | Measured | Visual / approval |
|---|---|---|---|
| M1 Capture | passed | `gates/m1_report.json` pass | neutral front frame verified |
| M2 Shape | passed | `gates/m2_final_fit54.json` numeric pass | accepted (fit54) |
| M3 Rig | passed | `gates/m3_report.json` pass (874 bones, 858 face shapes) | David: "Looks right, move on" |
| M4 Surface | in progress | per piece below | not passed |
| M5 Assembly | planned | not run on current surface | - |
| M6 Likeness review | planned | - | - |

## M4 pieces

### Eyes (Unreal, layered: cornea, iris, eye white, lid shadow, tear line, lashes)
Gate files: `gates/eyegate<pass>.json` (one eye, front view, one light). Pictures: `eyes_unreal_<pass>`, `eyes_gate_sheet_<pass>`, `eyes_vs_reference_<pass>`.
- **Pass 32** - Changed: lashes angled about 26 degrees down from straight ahead and capped at 4 mm, so from the front they form a continuous short fringe along the upper lid; brows cut to 2,410 finer strands, feathered at the nose end, colour lifted to a softer brown. Check renders are now shot twice and the second kept (three repeat runs agree).
  Measured (pass 31, before the brow change): cornea, iris, eye white, lid shadow, tear line pass. Lashes FAIL (21% of lash area in loose pieces, limit 12%; coverage just under minimum). The lash check cannot see lashes where they cross the dark iris.
  Visual: lashes read as a thin dark upper-lid line at face distance; brows soft with skin showing through. Still wrong: whites too clean; brow tail faint and a little patchy; not saved into the character.
  Next: hair items (back step, right-side streak, sideburn tuft, top front).
- **Pass 26** - Changed: lashes shortened to about 3.8 mm (455 strands), shorter and fewer toward the corners, none on the last 2 mm at each corner; lash check now treats a short piece that starts at the lid margin as a short lash, not a broken stroke.
  Measured: cornea, iris, eye white, lid shadow, tear line pass. Lashes FAIL (18% of lash area in loose pieces, limit 12%; lash coverage of the picture just under its minimum).
  Measurement noise: the same scene rendered three times gave iris lightness 4.9, 8.5 and 8.3 (minimum 7), so single iris/eye-white results near a limit are not reliable yet.
  Visual, still wrong: lashes at one end of the lid stick out sideways and longer than the rest; whites too clean; brows unchanged.
  Next: the sideways lashes, steady the check renders, then brows.
- **Pass 20** - Changed: lash strips replaced by 448 real hair strands on the upper lid, short, straight, forward and slightly down; no lower lashes. Lash check changed from "dark above the lid" to "unbroken fringe along the lid".
  Measured: cornea, eye white, lid shadow, tear line pass. Iris FAIL (lightness 6.92, minimum 7; the lashes now shade it). Lashes FAIL (46% of lash area in broken pieces, limit 12%).
  Visual, still wrong: inner-end lashes too long and tangled over the white; fringe thin elsewhere; whites too clean.
  Next: shorten/thin inner-end lashes, recheck iris.
- **Pass 18** - first strand lashes: too long, hanging across the iris. Lashes FAIL.
- **Pass 13-16** - brows lengthened past the outer eye corner and lifted to dark brown; iris darkened; tear-line check repaired.
- **Pass 12** - lashes soft-edged and half length; brows thinned. Lashes and tear line FAIL.
- **Pass 7** - per-layer checks written; all six passed their numbers while lashes were visibly broken, so the lash check was tightened afterwards.
- **Pass 1** - painted eyeball replaced by MetaHuman layered eye shader.
- `eyes_painted_*`: the earlier painted-eyeball approach in Blender (superseded).
- Style target: David's own features (`eyes_features_1/2`) rendered in the Death Stranding manner (soft off-white whites, wet lower rim, fine sparse lashes).

### Brows
- Current (eye pass 32): 2,410 finer strands, softer brown, feathered at the nose end, tail extended 8 mm (inferred; the capture dropped it).
- Visual, still wrong: tail faint and a little patchy. No scripted brow check yet.

### Hair (`hair_<pass>` four sides beside photos, `hair_close_<pass>`, `hair_unreal_<pass>`)
- David on the fade and temple (shown passes 46/47 and Unreal sheet 50): "Fade reads right". Covers fade and temple only.
- **Pass 52** - top front widened, nape stubble 1.4 cm further down, right side denser behind the temple.
- Open: back step from full hair to stubble too quick; paler streak behind the right temple; small stray sideburn tuft on the right; top neater than the right-side photo.
- `hair_blockout_*`, `hair_cards_*`: earlier approaches before strand hair.
- Not done: hair cards (on hold), groom binding that follows the face (attached to the head bone only).

### Skin
- Texture c11 approved direction (idealized). In Unreal: subsurface scatter tuned, tone close to approved (slightly yellower).
- Visual, still wrong: smooth with no fine surface detail; cheeks darker than forehead in Unreal.

### Teeth and mouth (`teeth_<pass>`)
- First pass only: own colour texture and glossy material in Unreal.
- Still wrong: gums too bright, soft gum margin, no variation between teeth; not checked through an open mouth.

## Hair pass 57 (not passed; cards on hold)
- Changed: back grade from stubble to full length spread over about 1.7x the height; thinning of 4-15 mm hair now only at the back, so the pale streak behind the right temple is mostly closed; scalp under the upper fade darker on both sides; sideburn skin slightly darkened.
- Still wrong: back has a mottled middle zone; sideburn reads grey rather than dark; top front unchanged (neater and lower than the right-side photo). Unreal still holds groom 50.
- Next: top front shape, then re-import to Unreal.

## Hair pass 58 (not passed; cards on hold)
- Changed: top front: more strands lift at the tip (42% from 30%), lift up to 10 mm (from 7), wider length spread, for the uneven spikes of the right-side photo.
- Still wrong: from the front the top is now taller and more peaked than the front photo; back mid-grade mottled; sideburn grey. Unreal still holds groom 50.
- Next: re-import to Unreal, rerun the scripted surface gate.

## Hair pass 60 (not passed; cards on hold)
- Reran the scripted hair outline check against three capture frames (pass limit: overlap >= 0.70). Pass 58 (spikier top) scored 0.52 / 0.57 / 0.61: too tall, and forehead hairline too high.
- Changed: spiky top partly undone (lift 34%, 8 mm), top 6 mm lower, forehead hairline 4 mm lower at centre and up to 7 mm lower toward the corners, side overhang 8 mm (was 12).
- Pass 60 scores 0.57 / 0.64 / 0.67: fail. Still too tall at the top on his right; hairline 6 mm high in one view.
- Still wrong by eye: back mid-grade mottled; sideburn grey. Unreal holds groom 58.

## Hair pass 62 (not passed; cards on hold)
- Pass 60/61 direction dropped: the outline check compares against the capture video (flatter, swept hair), and David chose the look of his four photos. Top and hairline restored to pass 58 (strand-for-strand identical before the sideburn change). The capture outline check is information only.
- Changed: sideburn hair longer (1.6 mm at the bottom to 4.2 mm at the top, was 1.3-2.5), skin darkening under it reduced, so it reads as dark hair joined to the temple.
- Still wrong: back mid-grade mottled; awaiting David on flatter versus spikier top.

## Hair pass 68 (not passed; cards on hold)
- David's decisions applied: sideburn removed (no hair in front of the ear below the ear top); fade about 1.4 cm lower on sides and back (about 15% of the fade height) so less skin shows; top flatter and lower like his front photo (fewer lifted tips 25%, 6 mm lift, centre lowered, front no longer taller than the rest).
- Also: each fade strand now takes the length at its own root (was its guide's), to remove guide-sized patches in the back grade.
- Re-imported to Unreal with the skin texture. Sideburn bar gone in Unreal.
- Still wrong: lowering the fade changes the fade David approved earlier, awaiting his read; back mid-grade still slightly uneven in Blender; judged by eye, no scripted check against his photos.

## Eye pass 35 (not passed)
- David: whites too white, iris must be distinct from the pupil and detailed (iris reference photo).
- Changed: eye white multiplier 1.75 -> 1.28 (off-white), pinker corners, faint veins, lid shadow 0.12 -> 0.18; iris warm dark brown with stronger fibre shading; pupil edge sharper.
- Gate limits changed to David's request: eye-white lightness range 62-90 -> 52-66; pupil must be darker than iris by 5 (was 3).
- Checks: cornea, lid shadow, tear line pass. Iris fails (pupil darker by 3.2, needs 5: a sky reflection crosses the pupil). Eye white fails (chroma 14.7, limit 14). Lashes fail (17% loose pieces, limit 12%).
- Still wrong: iris fibres are soft, not as crisp as the reference; open level only, not saved into fit54t or Blender.

## Hair pass 74 (not passed; cards on hold; Blender only)
- David: front more like his swept-back image; side-front looked bare, wants stubble below it; side fade too sharp, wants it more gradual.
- Changed: side-front below the hair and in front of the ear carries 1 to 2.6 mm stubble; the hard vertical edge beside the forehead is a soft diagonal that starts as stubble; side fade spread over a taller band; front strands sweep up and back in longer locks with less tip lift. No sideburn below the ear top.
- Still wrong: front still peaks at the centre and reads as short spikes; side-front stubble lighter and sparser than his photos; back mid-grade slightly mottled. Judged by eye, no scripted hair check rerun. Not yet in Unreal.

## Eye pass 36 (not passed)
- Iris replaced by one authored from David's iris reference (very dark warm brown, radial fibres, collarette, darker limbus).
- Checks: cornea, lid shadow, tear line pass. Iris fails (lightness 6.4, min 7; pupil darker by 4.3, needs 5). Eye white fails (chroma 14.7, limit 14). Lashes fail (17% loose pieces, limit 12%).
- Next: inner and outer eye corners to David's reference photo (upper lid overlapping the lower at the outer corner, no open pink wedge; small rounded inner notch partly covered by the lid fold).

## Hair pass 77 (not passed; cards on hold; Blender only)
- David: left and right sides should look like a natural fade; on pass 75 he said "Keep refining" (bare-skin height not changed).
- Changed (75-77): the fade keeps near-full root density and only shortens (147k strands, was 112k); finer stubble shafts; scalp under stubble is tinted grey-black rather than darkened skin tone; scalp under 5-15 mm hair darker so the fade runs dark to light one way; temple edge and the front-of-ear stubble edge feathered wider.
- Still wrong: front-of-ear stubble still ends in a visible diagonal edge against the cheek; faint lighter streak mid-fade on his right; less bare skin at the bottom than his photos; top front unchanged (still peaks at the centre). Judged by eye, no scripted hair check rerun; not yet in Unreal.

## Eye corners pass 7 (not passed; Unreal, derivative character fit54u; fit54t untouched)
- David: outer corner per reference IMG_5553, and inner corners too.
- Changed: neutral DNA positions of head, lid shadow, tear line, caruncle and lash cards moved together (l3_eyes/eye_corners.py). Inner corner 2-3 mm shorter, slightly raised, last 2 mm of the tip closed (blunt notch with a skin fold beyond). Outer corner: opening closes to a slim taper, upper lid line carries past, tear line tucked. Left lower lid brought forward where the iris showed through. Strand lashes regenerated on the new lid (470 upper, ~3 mm, denser outer third).
- Still wrong: a glossy speck at the end of the inner fold; inner notch still shows more wet pink than the reference; outer corner on his left eye still shows a pale sliver of white past the lashes; eye-layer gates not rerun on fit54u; expressions (blink) not checked on fit54u.

## Hair pass 80, eye corners pass 11, eye gate run 37 (2026-12-04)
**Changed**
- Hair: front-of-ear stubble and the scalp shading under it now fall off over ~1.5 cm toward the cheek (the hard edge was the scalp shading, not stray strands). Hairline density falloff 13 mm (was 7).
- Eyes (fit54u copy, fit54t untouched): upper lid margin lowered ~2.7 mm over the iris, lower lid raised ~0.7 mm, for a narrow almond opening. Inner corner fold cleaned. Upper lashes regenerated on the new lid: 774 strands, ~2.9 mm.
**Measured (eye gate run 37, taken before the lid lowering)**
- Pass: cornea, lid shadow, tear line, lashes (loose fragments 0.05, limit 0.12).
- Fail: iris (L 6.14, min 7; pupil darker by 4.26, min 5), sclera (chroma 14.74, max 14).
**Visual verdict:** not passed.
**Open**
- Fade: faint lighter streak mid-fade on his right and on the back. Top front still peaks at centre. Not yet in Unreal.
- Eyes: inner corner slightly too wet-pink; pale sliver at one outer corner; iris/sclera gate fails; gate not rerun after lid lowering; blink untested.
**Next:** eye gate on the lowered lid, blink test, fade into Unreal, mid-fade streak, top front.

## Eye corners pass 14, eye gate run 38 (2026-12-04)
**Changed** (fit54u copy)
- Lid lowering now spreads up to the brow instead of moving only the margin; upper lid lowered 2.4 mm (was 2.7).
- Lashes laid outward along the lid (713 strands, ~2.9 mm, thinner shafts) so they read as a line, not upright spikes.
- DNA vertex normals are now updated for moved vertices.
**Measured (gate run 38, on pass 11 lid)**
- Pass: cornea, iris (L 7.97, pupil darker by 6.11), tear line.
- Fail: sclera chroma 14.98 (max 14); lid shadow darkening 0.8; lash loose fragments 0.13 (max 0.12).
- Iris result flipped from run 37 with no iris change, so it is at the limit, not settled.
**Visual verdict:** not passed.
**Open**
- A pale ridge still runs above the upper lid margin. Ruled out: skin texture, a crease pocket in the mesh, stale normals. Cause not found.
- Lashes are heavy at both ends and run past the outer corner. Inner corner slightly too wet-pink. Blink untested.
**Next:** find the ridge (render shading buffers one at a time), trim lash ends, blink test.

## Eye corners pass 15 (2026-12-04)
**Changed** (fit54u copy)
- Ridge above the upper lid traced to geometry, seen in a side render: (1) my lid lowering pushed only the skin nearest the eyeball forward, leaving a step about 9 mm above the lid margin; (2) the base mesh has a crease groove about 1.5 mm above the margin. The push now fades out smoothly with distance from the eyeball, and 110 groove vertices are brought forward to the surrounding skin (highest-detail mesh only).
**Measured:** centre-of-lid depth profile is now monotonic above the margin (no step); eye gate not rerun.
**Visual verdict:** not passed. Ridge much weaker at mid-lid; a faint band remains toward both corners.
**Open:** residual groove toward the corners; lash ends heavy and past the outer corner; inner corner slightly too wet-pink; lower-detail meshes not smoothed; blink untested.
**Next:** residual groove, lash ends, blink test, eye gate.

## Eye corners pass 16 (2026-12-04)
**Incident:** disk filled (551 MB free); Unreal crashed and the fit54u character asset was saved truncated. Freed 8 GB (Unreal derived-data cache, temp), rebuilt fit54u from fit54t + the edited neutral. fit54t untouched.
**Changed** (fit54u copy)
- Groove fill now covers the whole lid width (206 vertices, was 110).
- Lashes lean outward less toward the corners; they no longer run past the outer corner.
**Measured:** eye gate not rerun.
**Visual verdict:** not passed. A glossy band still follows the lid about 1.5 mm above the margin, strongest at the inner corners; from the side it is the rounded roll of the lid margin catching light, not a groove.
**Open:** lid-margin roll/gloss; lashes now thin and clumped mid-lid; inner corner slightly too wet-pink; lower-detail meshes not smoothed; blink untested; fade not in Unreal.
**Next:** flatten the lid-margin roll and lower its gloss, even out lash density, blink test, eye gate.

## Eye corners pass 19 (2026-12-04)
**Method change** (fit54u copy; fit54t untouched): the hand-made lid lowering, groove fill and membrane experiments (passes 11-18) are dropped. The lids are now part-closed by the rig's own blink (RigLogic joints + skin weights, blink 0.24, about 2.5 mm at mid-lid), and the brow fold above the lid is carried down with it so the lid stays hooded. Corner edits are applied on top. All detail levels of the head mesh get the same edit.
**Measured:** blink posed at 0.5 / 0.8 / 1.0 on the new shape: lids meet at about 0.8; at 1.0 the upper lid overshoots the lower lid by about 2 mm. Eye gate not rerun.
**Visual verdict:** not passed. The glossy band/roll above the upper lid is gone; a soft matte fold edge remains a few mm above the lash line.
**Open:** soft fold edge; blink overshoot at full blink; a small pit above the inner corner when blinking; lash ends scattered over the eye white at both corners; inner corner slightly too wet-pink; fade not in Unreal.
**Next:** cap the blink range, soften the fold edge, clean lash ends, eye gate.

## Eye corners pass 23 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lash roots now come from the lash cards stored in the character file itself, not an older copy of them (the older copy sat a median 0.45 mm, at most 2.3 mm, from the current cards). The brow fold now stops a set distance above the lowered lid margin so it no longer covers the lash roots. Lashes lean outward less (0.5, was 0.8). 678 upper strands, median 2.8 mm.
**Measured:** nothing new; eye gate not rerun, blink not rerun on this shape.
**Visual verdict:** not passed. Lashes read as a more even dark line along the lid in the middle; the fold above the lid still shows as a visible edge running from the inner corner over the lid.
**Open:** fold edge above the lid (reads as a crease); lash ends still break up into separate strokes at both corners; bright glossy line along the lower lid; inner corner too wet-pink; blink overshoot at full blink; inner-corner pit when blinking; fade not in Unreal; disk at 2.6 GB free.
**Next:** fold edge, lower-lid gloss and inner-corner pink, lash ends, then blink cap and eye gate.

## Eye corners pass 27 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): skin now reads roughness, specular and under-skin scatter from a map instead of one value for the whole face; along both lid margins and in the inner-corner pocket the skin is matte, low-specular and scatters less. Layer on/off renders showed the bright lower-lid line was the skin of the lid rim, not the tear line, and the skin texture at the inner corner is not pink (the pink was light scattering in the pocket). Lid shadow layer widened toward the inner corner and under the upper lid; tear line opacity 0.006. Blink: the blink's joint travel is scaled to 0.735 in the fit54u character file because the open eye starts part-closed.
**Measured:** lid gap on the tear-line mesh at full blink, inner/mid/outer, mm: left -1.59/-2.60/-2.88, right -0.98/-2.46/-3.17; untouched fit54t at full blink: -1.47/-2.20/-2.67 and -0.85/-2.25/-3.11 (was -4.6 mid before the scale). Eye gate not rerun.
**Visual verdict:** not passed. Bright lower-lid line gone; inner corners no longer glossy, pink muted.
**Open:** lash ends still scatter over the eye white at the outer end (his right eye) and inner end (his left eye); a dark smear under the iris on the lower lid; soft fold at the inner corner above the lid; blink only measured on the mesh, not viewed in Unreal; combination expressions with blink not rescaled; eye gate; fade not in Unreal; disk 3.0 GB free.
**Next:** lash ends, eye gate, blink viewed in Unreal, then the fade in Unreal.

## Eye corners pass 29 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): upper lashes stop 40 % of the way short of each corner (were 22 %) and are denser and thicker in between (778 strands, 30 micron, median 2.8 mm). Lid shadow layer eased back (strength 0.2) after the first widening greyed the nasal eye white. Added an eye catchlight to the review light: a small weak lamp in front of the face that leaves one highlight on each cornea.
**Measured (eye gate 41, one eye):** cornea PASS (1 highlight, 77 px); iris PASS (L 12.2, pupil darker by 10.2, fibre detail 3.6); lid shadow PASS; tear line PASS; sclera FAIL (L 51.0, min 52; 4.1 above skin, min 6; blotch 9.2, max 9; chroma 13.8 passes); lashes FAIL (coverage along lid 0.66; loose-fragment share 0.81, was 0.08 on the same lashes one run earlier without the catchlight, so that number is not trusted).
**Visual verdict:** not passed. Both eyes carry a small catchlight and read as wet; lower-lid line and corner gloss gone; lashes a dark line with a few stray strokes at the temple end.
**Open:** eye white slightly dark and uneven on the nasal side; stray lash strokes at the temple end; lash gate numbers unstable; soft fold above the inner corner; contact shadows and the tear-duct blend piece not done; blink not viewed in Unreal; fade not in Unreal.
**Next:** eye white evenness, lash gate stability, blink in Unreal, then the fade in Unreal.

## Eye corners pass 30 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): eye white now uses an authored plain off-white base (l3_eyes/david_sclera.png) in place of the stock sclera picture, whose painted edge showed as a ragged pale patch at the temple end of the narrow opening (switching veins, corner tint, irritation and gradient off one at a time did not remove it). Lash gate: loose-fragment share is now loose area over all lash area; before it was divided only by lashes not touching the iris circle, which is almost none on this narrow eye (that gave 0.81).
**Measured (eye gate 43, one eye):** cornea PASS; iris PASS (L 12.3, pupil darker by 10.3); lid shadow PASS; sclera FAIL (L 50.5, min 52; 4.0 above skin, min 6; unevenness 12.0, max 9; chroma 8.3 passes) - the mask includes the band shaded by the upper lid; tear line FAIL (continuity 0.58, min 0.6; it has read 0.58-0.75 over five runs with no tear change); lashes FAIL (coverage along lid 0.59, min 0.7; loose fragments 0.21, max 0.12).
**Visual verdict:** not passed. Whites read clean and even; catchlight in both eyes.
**Open:** lash line thin where it crosses the dark iris and stray strokes at the temple end; sclera and tear-line checks sit at their limits on the narrow opening; soft fold above inner corner; contact shadows, tear-duct blend piece; blink in Unreal; fade in Unreal.
**Next:** blink viewed in Unreal, lash strays, then the fade in Unreal.
**Blink viewed in Unreal (pass 30, _blink30.jpg: half blink | full blink):** lids close and meet along the whole eye at full blink with no gap, no upper lid riding over the lower and no pit at the inner corner. The strand lashes do not follow the lid: they stay where the open lid was, so they float on the lid skin during a blink (the lash strands are not yet attached to the moving skin). Blink combined with other expressions not viewed.

## Eye corners pass 31 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): the strand lashes are now attached to the skin of the fit54u head (a groom binding, /Game/Twin6Groom/David_Lashes_Binding), not just to the head bone, so they travel with the upper lid.
**Measured:** none; eye gate not rerun (open-eye render is unchanged from pass 30 by eye).
**Visual verdict:** not passed. _blink31.jpg (open | half | full blink): lashes ride the lid down and at full blink lie as a fringe over the closed lid line. Open eye looks the same as pass 30.
**Open:** one or two stray lash strands sit above the lid on his left eye at half/full blink; closed-eye lashes read slightly long and spiky; lash line thin over the iris; soft fold above inner corner; contact shadows, tear-duct blend piece; blink with other expressions; fade in Unreal.
**Next:** lash line fill and strays, then the fade in Unreal.

## Eye corners pass 33 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lash attachment to the lid skin is withdrawn. It built once (pass 31) and then crashed Unreal on each of five further builds (same assertion inside the engine's hair binding code, index -1 into an array of 8), with the pass-30 lashes and a denser set, on a fresh binding name, after a fresh fit54u re-import and after waiting for renders. Lashes are back on the head bone; scene restored to the pass-30 state (778 strands). lash_pass.sh now removes the lash actor before re-importing the lash groom.
**Measured:** none new.
**Visual verdict:** not passed. Open eye matches pass 30. During a blink the lashes again stay where the open lid was.
**Open:** lashes following the lid in a blink (cause of the engine crash not found); lash line fill and strays; soft fold above inner corner; contact shadows, tear-duct blend piece; blink with other expressions; fade in Unreal; disk 2.4 GB free.
**Next:** the fade in Unreal; lash attachment by another route (binding built against a mesh with fewer detail levels, or lash cards skinned to the lid for blinks).

## Hair fade in Unreal, sheet 81 (2026-12-04)
**Changed:** the latest strand groom (the _side80 fade: full density through the fade, grey-black stubble, feathered front-of-ear edge, no sideburn, fade 15 % lower) is re-imported into Unreal on the fit54u review head. Four sides: _ue_sheet81.jpg.
**Measured:** none; no scripted hair check rerun.
**Visual verdict:** not passed. Both sides grade from skin through stubble to full hair without a hard line or pale band; back grades evenly.
**Open:** top front still stands in short spikes with a centre peak (his photo is flatter and swept back); hairline at the temples is a sharp dark edge against the forehead; one stray strand at the top of each ear; fade starts slightly higher on his left than his right; cards on hold.
**Next:** clear Unreal cache (disk 2.4 GB), then top front and temple edge.

## Hair top front in Unreal, sheet 83 (2026-12-04)
**Changed:** front locks lean back and across instead of standing up (groom.py FRONT_UP 0.3, FRONT_BACK 0.9, FRONT_HF -0.15, tip lift 4 mm); the dark mark at the top of each ear was a black arc painted in the skin colour map, not a strand, and is painted out (skin_groom.png; previous kept as skin_groom_81.png); hairline thinning band varies in width along the edge. Unreal cache cleared with the editor closed (2.4 -> 9.0 GB free). Four sides: _ue_sheet83.jpg.
**Measured:** none; no scripted hair check rerun.
**Visual verdict:** not passed. Top front is lower and sweeps back and to his left with no centre peak; ear marks gone; side and back fade unchanged.
**Open:** front hairline still a clean dark arc against the forehead; top still reads as fine separate spikes at the tips, narrower than his photo from the front; fade slightly higher on his left; cards on hold.
**Next:** lash line fill and lash follow in blink by another route; hairline edge.

## Eye blink pass 34: lashes follow the lid (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lash strands are attached to the lid skin again, by a route that does not crash. Cause of the pass-33 crashes: the binding was created with the asset factory, which leaves it unbuilt (its build call needs a callback the script did not pass); the editor then crashed when the lash component asked for it. The binding is now made with the engine's GroomLibrary call, which builds it, saved, and set on the component in a separate step (l3_eyes/lash_pass.sh). Not the cause: the head's 8 detail levels (a one-level copy crashed the same way, and its blink did not work). After the cache clear the fit54u head did not blink until its DNA was re-applied in Unreal (m3_take6_dna_u.py).
**Measured:** none new; eye gate not rerun.
**Visual verdict:** not passed. _blink34.jpg (open, half, full blink): lashes ride down with the upper lid and lie as a fringe along the closed lid line; lids close fully.
**Open:** closed-eye lashes read long and spiky; one stray strand above his left lid; the route has run once, not yet repeated after a lash regeneration; lash line thin over the iris; soft fold above inner corner; contact shadows, tear-duct blend piece; blink with other expressions.
**Next:** repeat the attachment after regenerating a fuller, shorter lash set; eye gate; blink with expressions.

## Eye pass 35: fuller, shorter lashes that follow the lid; eye gate 44 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lashes regenerated and re-attached to the lid five times in a row with no crash (l3_eyes/lash_pass.sh now includes the attachment). 1037 upper strands (was 778), median 2.1 mm (was 2.8), thinner shafts (22 um), droop 12 deg. Strands left behind above the lid in a blink were attached to the brow fold that overlaps the lid margin, not the margin: roots now start 0.3 mm lower (LASH_DROP). Tried and not used: snapping roots onto the lid skin (LASH_SNAP) left more strands on the fold. New l3_eyes/blink_shot.sh shoots open / half / full blink.
**Measured (eyegate44, his right eye):** cornea, iris, lid shadow, tear line pass (tear continuity 0.61, min 0.6). Eye white fails: L 50.7 (min 52), above skin 3.9 (min 6), blotch 11.9 (max 9). Lashes fail: area 0.5% of frame (min 1%), line coverage 63% (min 70%), loose pieces 17% (max 12%).
**Visual verdict:** not passed. _blink35.jpg: no strands left above the lid at full blink; closed-eye fringe shorter and more even. _corner35.jpg: lash line reads as a continuous dark edge over the iris.
**Open:** thin scratchy strokes over the eye white at the temple end of his right eye and nose end of his left; one strand above his left lid at half blink; soft fold above inner corner; eye-white gate; contact shadows, tear-duct blend piece; blink with other expressions.
**Next:** shorten and thin out the lash ends; blink with expressions; contact shadows and tear-duct piece.

## Eye pass 36: lash ends, blink with expressions; eye gate 45 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lashes shorten faster and tilt up toward both corners (LASH_TAPER 0.9, LASH_ENDUP 1.4; 1037 strands, median 1.8 mm). Tried and reverted: thicker shafts (32 um: bolder flecks), roots moved 0.6 mm forward (every lash attached to the brow fold and stayed behind in a blink). New l3_eyes/expr_shot.sh shoots six combined expressions.
**Measured (eyegate45, his right eye):** cornea, iris, lid shadow, tear line pass. Eye white fails: L 51.0 (min 52), above skin 3.7 (min 6), blotch 11.9 (max 9). Lashes fail: coverage 61% (min 70%), loose pieces 23% (max 12%), area under 1%. The lash check finds lashes by on/off difference and misses those lying over the lid-shaded top of the iris (black on near-black), so coverage is under-read there (_lashdbg.jpg).
**Visual verdict:** not passed. _corner36.jpg: the long strokes over the eye white are now short flecks. _blink36.jpg: lashes follow, none left above the lid at full blink. _expr36.jpg: lids and lashes hold together in smile + half blink, smile + squint, brows up + wide, brows down + full blink, look down, look left; no gaps or lid crossing.
**Open:** flecks over the eye white at the lash ends; in smile + squint a pale sliver sticks out at each inner corner; brow hair smears into a blur with brows down; eyes wide open read round with white all around the iris; lash check under-reads; eye-white gate; contact shadows; tear-duct blend piece.
**Next:** contact shadows and tear-duct blend piece; inner-corner sliver in squint; brow blur.

## Eye pass 47: lashes read as a downward fringe; tear-duct piece and contact shadows on (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): (1) Cause of the scratchy flecks over the eye white found: the lashes leaned 39 deg sideways (LASH_OUT 0.8), so from the front each one showed as a short horizontal dash. Now LASH_OUT 0.3 and droop 25 deg (was 12): they show as fine downward lashes. 1037 strands. Ruled out first, by test: lash shadows, the lid-shadow and tear layers, strands dipping into the lid skin (LASH_CLEAR, not used: lifted strands stopped following the lid in a blink). (2) Tear-duct blend piece (cartilage mesh) shown with the head skin material; the plugin ships no material for it. (3) Screen-space contact shadows on the key light (length 0.02) so lids and lashes shade the eyeball.
**Measured (eyegate46, his right eye, run on the LASH_CLEAR variant of these lashes):** cornea, iris, lid shadow pass. Eye white fails: L 51.2 (min 52), above skin 4.0 (min 6), blotch 11.8 (max 9). Tear line fails: continuity 0.59 (min 0.6; reads 0.58 to 0.75 run to run). Lashes fail: coverage 58% (min 70%), loose pieces 41% (max 12%); separate fine lashes count as loose pieces.
**Visual verdict:** not passed. _corner47.jpg: lashes read as a fine dark fringe along the upper lid, no horizontal flecks. _blink47.jpg: lashes follow the lid at half and full blink.
**Open:** the fringe is sparse at both ends (separate ticks); closed-eye lashes hang about 2 mm below the lid line; tear-duct piece and contact shadows make only a small visible difference; soft fold above the inner corner; eye-white gate; lash check counts separate lashes as loose pieces; expressions not re-shot on this set.
**Next:** denser, shorter lash ends; re-shoot expressions; eye-white evenness; then the front hairline.

## Eye pass 53: thicker, shorter lashes; brighter eye white; lash check reworked; eye gate 51 (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): lash shafts 38 um (was 22: under half a pixel wide in the close-up, so they rendered as broken dashes), median length 1.1 mm (was 1.8), 1190 strands; settings saved in l3_eyes/lash_current.sh. Eye-white colour multiply 1.40 (was 1.28). Expressions re-shot (_expr50.jpg, same lash set). Tried and reverted: lashes run closer to both corners and denser (crossing strokes over the eye white), softer lid shadow (lost the shaded band under the lid), 60 um shafts (reads as mascara).
**Check changes (gates/eye_layer_gates.py):** eye-white unevenness no longer counts lash pixels; lash coverage counted over eye-white columns only (black lashes over the dark iris do not show in the on/off difference); lash area minimum lowered from 1% to 0.3% of frame, since the 2.9 mm lashes that reached 1% were rejected by eye as too heavy.
**Measured (eyegate51, his right eye, this lash set):** cornea, iris, lid shadow pass. Eye white: L 53.9 (min 52) and above skin 6.3 (min 6) now pass; blotch 11.5 (max 9) fails. Tear line fails: continuity 0.58 (min 0.6). Lashes fail: area 0.28% (min 0.3%), coverage 53% (min 70%), loose pieces 30% (max 12%).
**Visual verdict:** not passed. _corner53.jpg: lashes read as a fine, subtle fringe; whites lighter. _blink53.jpg: lashes follow the lid. _expr50.jpg: lids and lashes hold in all six expressions.
**Open:** fringe sparse over the eye white toward both ends (the 53% coverage); at full blink the lashes show 1 to 2 mm below the lid seam as broken pieces (they dip into the lower lid); eye white graded dark to light across the eye; brow hair blurs with brows down; soft fold above inner corner; paler patch of skin on the upper lid.
**Next:** closed-eye lashes; lash ends; then the front hairline.

## Closed-eye lashes: two tries, neither kept (2026-12-04)
Shallower lash angle (12 deg, was 25): closed-eye lashes still broken below the lid line and the open-eye fringe got sparser (_corner54, _blink54). Roots 0.25 mm further forward: the lashes attached to the brow fold again and stayed above the lid in a blink (_blink55); the attachment picks the nearest skin triangle and the fold lies within about 0.3 mm of the lid margin. Pass 53 lash set restored (l3_eyes/lash_current.sh). Open: closed-eye lashes.

## Hair pass 84: forehead hairline softened (2026-12-04)
**Cause found:** the clean dark arc at the front hairline was in the skin texture, not the strands: the scalp shading under the hair went from skin to near-black within about 6 mm in one smooth arc. Changing the strands (pass 83) could not show.
**Changed:** l5_groom/hairline_soft.py re-ramps that shading over 22 mm with an irregular lower edge (3 mm waves) and grain, forehead only (within 55 deg of centre). Old texture kept as skin_groom_83.png.
**Visual verdict:** not passed; judged by eye. _ue_sheet84.jpg front: the centre of the hairline now thins into the forehead with skin showing between hairs.
**Open:** temple corners and the edge down each side of the forehead are still a sharp dark line; top tips read as separate spikes; front silhouette narrower than the photo; fade starts higher on his left.
**Next:** the temple edge the same way; closed-eye lashes.

## Hair pass 85: temple edge softened; closed-eye lashes third try, not kept (2026-12-04)
**Hair, changed:** l5_groom/temple_soft.py re-ramps the scalp shading down each side of the forehead over 14 mm, measured in from the bare-skin edge, with an irregular edge (the forehead fix of pass 84 works by height and could not reach this near-vertical edge). Texture before it kept as skin_groom_84.png.
**Hair, visual verdict:** not passed; judged by eye. _ue_sheet85.jpg: from the sides the temple edge thins into the skin; from the front the temple corners are still dark, because the hair mass above overhangs them.
**Closed-eye lashes:** third try (LASH_BLINKCLEAR in lash_groom.py: carry each strand to the full-blink pose with its lid triangle, which turns 23 deg median and up to 53 deg, and push it out of the closed-eye skin; 589 of 1190 strands were inside, up to 1.1 mm, 0 after). The close-up looked the same (_blink58.jpg), so strands inside the skin are not the cause of the broken look. Not used; pass 53 set restored.
**Open:** closed-eye lashes read as broken pieces in the close-up (cause not found; not yet checked whether it shows at normal viewing distance); top tips read as spikes; front silhouette narrow; fade higher on his left.
**Next:** check the closed-eye lashes at normal viewing distance; front silhouette width.

## Hair pass 86: thicker locks on top (2026-12-04)
**Changed:** strands gather into 1,500 locks (was about 4,900), same 141k strands (groom.py 100000 1500 3 4, FRONT_UP 0.3, FRONT_BACK 0.9, FRONT_HF -0.15). Previous groom kept as hair_groom_85.npz.
**Visual verdict:** not passed; judged by eye against refs/photos/front.jpg. _ue_sheet86.jpg: the top reads as tufts instead of a haze of fine spikes, closer to the photo.
**Open:** the photo's top is taller and sweeps up toward his left in a few large tufts, ours leans back lower; silhouette at the upper sides a little narrower; fade higher on his left.
**Next:** eye-white evenness; tear line.

## Eye pass 59: darker iris; eye white compared with his photos (2026-12-04)
**Changed** (fit54u copy; fit54t untouched): iris colour multiply 0.40/0.27/0.19 (was 0.62/0.44/0.32), toward his very dark brown.
**Measured on his photos** (gates/ref_kit_take6/front.png, capture frame, eyes about 70 px wide, so coarse): iris L about 7; eye white L 32 to 43 against skin L 49, i.e. his eye whites photograph darker than his skin, shaded by the lids. Ours: iris L 10.5, eye white L 52.7, 6 above skin. The eye-white gate (min L 52, min 6 above skin) therefore asks for whiter eyes than his photos show; left as is (idealized look), flagged for his call. The photos are too small to calibrate the unevenness limit.
**Measured (eyegate59, his right eye):** cornea, iris (L 10.5, pupil darker by 9.2), lid shadow pass. Eye white fails on unevenness only (11.9, max 9). Tear line fails (continuity 0.58, min 0.6). Lashes fail (coverage 52%, loose pieces, area at the 0.3% minimum).
**Visual verdict:** not passed. _corner59.jpg: iris reads very dark brown with the radial detail and pupil still visible.
**Open:** as eye pass 53.

## Eye pass 61: eye whites shaded down; tear line stronger; eye-white check ranges changed (2026-12-04)
**Decision source:** 3D Modeling's reversible default (David has not answered): shade the whites toward his photos; his words were "my eyes are too white. they dont look natural colored".
**Changed** (fit54u copy; fit54t untouched): eye-white colour multiply 1.12 (was 1.40); tear-line opacity 0.015 (was 0.006).
**Check change (gates/eye_layer_gates.py):** eye-white lightness range now 38 to 52 (was 52 to 66) and lightness relative to skin -12 to +3 (was +6 to +45). The old ranges demanded whites brighter than his skin; his photos show them darker (L 32 to 43, skin 49). Earlier eye-white results are not comparable.
**Measured (eyegate61, his right eye):** cornea, iris, lid shadow pass. Tear line passes (continuity 0.80, min 0.6). Eye white: L 48.1, 0.5 above skin, pass; unevenness 10.6 (max 9) fails. Lashes fail (coverage 52%, min 70%; loose pieces).
**Visual verdict:** not passed. _corner61.jpg: whites read light grey, about as light as the skin.
**Open:** a pale straight streak along the lower lid under the iris (tear line, now more visible); eye-white unevenness; lash coverage toward both ends; closed-eye lashes in close-up; soft fold above the inner corner.
**Next:** raise the hair front to the photo's height (3D Modeling's default).

## Hair pass 87: front raised to the photo's height (2026-12-04)
**Decision source:** 3D Modeling's reversible default (David has not answered): match the photo's top height.
**Changed:** groom.py FRONT_UP 0.75, FRONT_BACK 0.4, FRONT_HF 0.7, new TOP_H 1.3 (top and front hair height x1.3), tip lift 9 mm. Top of hair z 1.779 m (pass 86: 1.768). 141,403 strands, 1,500 guides.
**Measured:** no scripted hair check rerun.
**Visual verdict:** not passed. _hair87_cmp.jpg (Unreal front, his photo, Unreal side): the top now stands about as tall as in the photo and sweeps up toward his left.
**Open:** tips are still fine spikes where the photo has a few broad tufts; upper sides flare wider than the photo; a reddish stubble band along the front hairline; fade starts slightly higher on his left.

## Hair pass 88: broader tufts, narrower upper sides (2026-12-04)
**Changed:** 600 guide locks (was 1,500), clump strength 0.62 (was 0.42), sideways stand-out of the upper sides 4 mm (was 12 mm). Front height as pass 87. x range -0.112 to 0.102 m, top z 1.782 m. Pass 87 groom kept as hair_groom_87.npz.
**Measured:** no scripted hair check rerun.
**Visual verdict:** not passed. _hair88_cmp.jpg (Unreal front, his photo, Unreal left and right sides): the top reads as broader tufts swept up toward his left, and the silhouette is closer to the photo's width.
**Open:** tufts still end in sharper points than the photo's soft ends; the mass leans further to his left than the photo; reddish stubble band along the front hairline; fade starts slightly higher on his left.

## Eye pass 69: iris darker, eye check re-anchored, lid-shadow sheet cleared of the eyeball (2026-12-04)
**Changed (fit54u only):** eyeshell (lid-shadow sheet) vertices that sat inside or under 0.3 mm from the eyeball moved out to 0.3 mm (l3_eyes/shell_clear.py: 28 left, 61 right; 21 and 32 were inside). Iris Color Multiply 0.60/0.42/0.30. Lashes unchanged (pass 53 set), re-bound to the rebuilt head.
**Check changed (results not comparable with earlier passes):** iris radius fixed at 231.5 px (the edge search gave 231-311 px depending on iris and eye-white brightness, which emptied the eye-white mask at pass 64); iris lightness is now the mean (range 5-12, was median 7-30) because the iris is dark gaps with bright fibres; pupil contrast uses the same mean.
**Measured (eyegate69, one eye):** cornea, iris (L 8.6, photos about 7; pupil darker by 8.5), lid shadow pass. Eye white: L 39.9, 7.0 below skin, pinkness 8.8 pass; unevenness 10.9 fails (limit 9). Tear line continuity 0.47 fails (min 0.6; was 0.80 at pass 61 under the old iris circle). Lashes: coverage 50% fails (min 70%); loose pieces 10% passes.
**Visual verdict:** not passed. _corner69.jpg: iris reads dark brown with fibres and a distinct pupil. Clearing the shadow sheet made no visible difference: a pale streak still runs along the lower lid under the iris and the eye white is still patchy. _blink70.jpg: lashes follow the lid; at full blink they still show as broken pieces below the lid line.
**Open:** eye-white unevenness and lower-lid streak (cause not found); tear-line continuity; lash ends; soft fold above the inner corner.

## Eye pass 72: tear line re-seated on the lid, eye-white corner tint reduced (2026-12-04)
**Cause found (lower-lid pale streak):** the tear-line mesh (eyeEdge) had drifted off the lid skin on fit54u: median 0.99 mm, max 3.6 mm from the head mesh (fit54t: 0.34 / 1.57). It showed as a pale wet band on the eye white under the iris. Not the tear-duct piece (hiding it left the streak).
**Changed (fit54u only):** l3_eyes/edge_follow.py re-seats every tear-line vertex with its fit54t offset from the 4 nearest head vertices (now 0.29 / 1.55 mm, all 4 detail levels), then shell_clear.py lifts the 63 that landed inside the eyeball to 0.05 mm clear. Sclera Corner Color 0.95/0.88/0.86 (was 0.70/0.52/0.50), Sclera Corner Size 0.15 (was 0.25), Sclera Color Multiply 1.00/0.99/0.97 (was 1.12/1.11/1.09). corner_shot.sh now respawns and re-attaches the lash strands after a scene rebuild (the rebuild dropped the attachment; _blink69 showed lashes left behind for that reason).
**Measured (eyegate72, one eye):** cornea, iris, lid shadow pass. Eye white: L 39.3, 7.8 below skin, pinkness 9.6 pass; unevenness 9.2 fails (limit 9; was 11.1). Tear line continuity 0.48 fails (min 0.6). Lashes: coverage 51% fails (min 70%).
**Visual verdict:** not passed. _corner72.jpg: the pale streak under the iris is gone on his right eye and fainter on his left; whites read as an even light grey, still darker toward the nose. _blink72.jpg, _expr72.jpg: lids and lashes hold together in open, half, full blink and six expressions.
**Open:** nose-side eye white still darker (L about 25-34 against 55 at the temple side, with the lid shadow off too); tear line now thin and faint; closed-eye lashes broken below the lid line; brow hair blurs with brows down; pale skin patches above the eyes in the expression shots; soft fold above the inner corner.

## Eye pass 75: tear line strengthened on its new seat (2026-12-04)
**Changed (fit54u only):** tear line Opacity 0.022 (was 0.01; 0.03 read as a wide pale band and was not kept). skin_rough.png regenerated from the re-seated tear line.
**Tried, not kept:** l3_eyes/lashline_shade.py, a thin dark band in the skin colour map along the upper lash roots (0.7 mm, 45%). No visible change from the front: that margin faces down under the brow fold. Skin map restored.
**Measured (eyegate75, one eye; the render includes the not-kept band, which did not show):** cornea, iris, lid shadow, tear line (continuity 0.75, min 0.6) pass. Eye white unevenness 9.3 fails (limit 9). Lashes coverage 51% fails (min 70%).
**Visual verdict:** not passed. _corner75.jpg: a thin moist line along the lower lid rim, no band on the eye white. Lashes over the eye white still read as separate ticks.
**Open:** as pass 72, minus the tear line.

## Hair pass 91: less lean, softer tuft ends, hairline band less red (2026-12-04)
**Changed:** groom.py gained FRONT_LF / TOP_LF (sideways sweep, now 0.6, was 1.0) and TIP_OPEN (0.6: locks spread again toward the tip). OUT_W 0 (was 4 mm). Run: FRONT_UP=0.75 FRONT_BACK=0.4 FRONT_HF=0.7 TOP_H=1.3 OUT_W=0 CLUMP=0.62 FRONT_LF=0.6 TOP_LF=0.6 TIP_OPEN=0.6 groom.py 100000 600 3 9 (saved hair_groom_91.npz; pass 88 is hair_groom_88.npz). New l5_groom/scalp_neutral.py: scalp shading in the skin colour map pulled from dark red-brown to a neutral dark (original kept as skin_groom_prehue.png).
**Measured:** none; no scripted hair check rerun.
**Visual verdict:** not passed. _ue_sheet91.jpg, _hair91_cmp.jpg: the top leans less to his left and the tuft ends are softer from the front; the front hairline band is less red, a faint one remains. From the sides the top and back still end in separate spikes; the hair over the temples hangs wider than in the photo; fade still starts slightly higher on his left.
**Next:** side-view spikes, temple width, fade height on his left.

## Hair pass 93: shorter crown, more tufts; compared with the profile and back photos (2026-12-04)
**Correction to pass 91:** "from the sides the top still ends in separate spikes" was judged against the front photo only. refs/photos/profile_right.jpg and back.jpg show his top does end in many short spiky tufts from the side. What differed was long locks sticking out behind the crown and too few, too large tufts.
**Changed:** groom.py CROWN_SHORT=0.45 (top hair up to 45% shorter toward the crown); 900 locks (was 600). Other settings as pass 91. Saved hair_groom_93.npz. A TIP 4 / TIP_OPEN 0.85 variant (pass 92) made no visible difference and was not kept.
**Measured:** none; no scripted hair check rerun.
**Visual verdict:** not passed. _hair93_cmp.jpg (Unreal four sides over profile_left, profile_right, back photos): the top no longer sticks out behind the head; tuft count and size from the side are close to profile_right. Tufts are still thinner and sharper than the photo's; a faint reddish hairline band remains; the fade sits lower than in the photos by David's request and still starts slightly higher on his left.
**Next:** fade height on his left; brow blur under brows-down.

## Eye pass 95: brow hairs follow the brow skin (2026-12-04)
**Changed (fit54u review scene only):** brow strands bound to the head skin with a groom binding (/Game/Twin6Groom/David_Brows_Binding), made and assigned by scripts/groom_ue_bind_lash.py with {"groom":"David_Brows","actor":"GroomBrows"}; corner_shot.sh re-assigns it after a rebuild. Before, the brows were fixed to the head bone and stayed put while the skin moved.
**Fade height, measured:** in hair_block.npz the 6 mm length line sits within 4 mm on both sides (slightly higher on his right). The higher start seen on his left is top hair sweeping over that side. Fade left as is.
**Found:** groom_ue_skin.py resets the eye and lash settings; groom_ue_eyes.py must be run after it (expr94 was shot without and showed white grainy eyes and long lashes; discarded).
**Measured:** none new; eye gates as pass 75.
**Visual verdict:** not passed. _expr95.jpg: brows down now shows brow hairs lying over the painted brow, no blur. Pale hard-edged skin patches remain above each eye toward the nose in every expression; closed-eye lashes still broken pieces below the lid line.
**Next:** the pale patches above the eyes; closed-eye lashes.

## Eye pass 96: pale hard-edged patches above the eyes removed (2026-12-04)
**Cause:** in the skin colour map (skin_groom.png) the painted brow under the brow strands ended in hard-edged grey patches at the nose end of each brow, with pale blotches above the brow and a pale dot on the bridge. Not the shine map: rendering with the shine map neutral changed only the lid rims.
**Changed:** new l5_groom/brow_clean.py: between the upper lids and the low forehead (and on the bridge) the colour map is rebuilt as smooth skin plus a blurred version of the brow darkening only. Original kept as skin_groom_prebrow.png.
**Measured:** none.
**Visual verdict:** not passed (M4). _browclean96.jpg (before over after): the patch beside his left brow and the dot on the bridge are gone; the brow strands sit on a soft shade.
**Open:** closed-eye lashes; eye-white unevenness 9.3; lash coverage 51%; fold above the inner corner; eyes read round when wide.

## Eye pass 97: full recheck after the brow and skin-map changes (2026-12-04)
**Changed:** nothing new; recheck of the state after passes 75, 95, 96.
**Measured (eyegate97, one eye):** cornea, iris (L 8.7, pupil darker by 8.7), lid shadow, tear line (continuity 0.75) pass. Eye white fails on unevenness only (9.34, limit 9; L 39.7, 7.4 below skin). Lashes fail on coverage only (50%, min 70%).
**Visual verdict:** not passed. _blink97.jpg: lids close fully, lashes follow the lid; at full blink the lashes show as broken dashes 1-2 mm below the lid line (close-up only). _expr97.jpg: all six expressions hold together; brows follow the skin; no pale patches.
**Open:** closed-eye lashes in close-up (three fixes tried, cause not found); eye-white unevenness; lash coverage vs the "subtle lashes" brief (a denser set passed at 72% and looked worse); soft fold above the inner corner; eyes round at full widen.

## Gate limits stay as set (2026-12-04)
3D Modeling, relaying David's position: numbers are evidence only, and limits we set ourselves are not moved to turn a fail into a pass. Lash coverage minimum stays 70% and eye-white unevenness limit stays 9; both keep being reported as failing, with the reason (short subtle lashes; shading from the upper lid and nose). Lashes stay short and subtle, not denser. David's own look at the renders decides the eyes.

## Brow pass 99: darker brow hairs (2026-12-04)
**Changed:** brow hair colour (M_DavidBrow base colour 0.13,0.10,0.085 -> 0.045,0.035,0.03) after putting the Unreal front view beside his front photo at face distance (_cmp98, _cmp99): ours read thin and pale, his are clearly dark. Strands unchanged (2410, 22 um); binding to the brow skin re-applied.
**Visual verdict:** not passed. Brow weight now close to the photo. His brows run longer toward the temple in a thin arched tail; ours stop about above the outer edge of the iris.
**Open:** brow tail length; reddish stubble band along the front hairline; eyes narrower than the photo with less iris showing (waits on David's eye-shape answer).

## Brow pass 100 + hair pass 103: brow tail, hairline band (2026-12-04)
**Changed:** brows: tail thinning 65% -> 30% (BROW_TAIL=0.3 python l5_groom/brows_groom.py 1 22; 2804 strands), imported and bound with the new l5_groom/brow_pass.sh. Hairline: l5_groom/scalp_band.py pulls the scalp shading toward a warm grey over the whole feathered edge (cap 0.55).
**Measured:** skin between the front hairline hairs: redness a* 19.0 -> 17.1, yellowness b* 17.9 -> 17.7, lightness unchanged 32 (forehead a* 20). Eye gates not rerun (eye untouched).
**Tried, not kept:** lower skin scatter under the scalp (SCALP_SSS in skin_rough.py, default off): no measurable change. A cool grey at cap 0.75 took a* to 15.1 but the bare fade skin behind the ears read blue-grey.
**Mistake caught:** after the brow re-import the binding step ran before the editor was ready and the brows fell back to the head bone (hidden under the skin with brows down, _expr102). Re-created and re-assigned; _expr103 shows them following. brow_pass.sh waits longer now.
**Visual verdict:** not passed. _ue_sheet103.jpg, _expr103.jpg. Brow weight and length close to the front photo; hairline band less red but still a darker band than his photo; faint grey cast on the bare fade skin from the side.
**Open:** closed-eye lashes in close-up; eye-white unevenness; lash coverage; inner-corner fold and round wide eyes (wait on David); tuft ends sharper than photos.

## Eye passes 105-108: closed-eye lashes via simulated blink line, not kept (2026-12-04)
**Changed (experimental, reverted):** l5_groom/lash_even.py (even root spacing) and l5_groom/lash_blinkline.py (shift neutral roots so the roots carried to full blink by their lid triangle sit on one smooth line; options: share of shift W, BL_ZONLY height-only).
**Measured (simulation only):** closed root height error 0.49 mm -> 0.006 mm mean per eye; roots moved p50 0.67 mm, max 2.5 mm at full shift. Eye gates not rerun.
**Visual verdict:** not kept. _blink105 (full shift), _blink106 (half), _blink107 (height only), _blink108 (0.7): full blink close-up still shows clumps and broken pieces below the lid seam in all four; 107 also left strands on the brow fold above the left eye, and the larger shifts thinned the open-eye fringe. So the triangle-carry simulation does not predict what Unreal's binding does in the blink. Pass 53 lashes restored and re-attached (_blink109 to confirm).
**Open:** closed-eye lashes in close-up (cause not found; five routes tried); eye-white unevenness 9.34 (limit 9) and lash coverage 50% (min 70%) still fail, limits unchanged.
**Also:** sent David (via 3D Modeling) the list of 16 eye/eyelid sources, all marked as search-excerpt only.

## Eye pass 113: stock MetaHuman lash mesh vs our strands, test only (2026-12-04)
**Changed (test, fit54u review scene only; scene left on our strands):** stock lash cards re-trimmed in their texture (l3_eyes/lash_tex_ue.py keep 0.3, was 0.6; previous texture kept as David_Eyelashes_UE_p110.png). eye_params "lash": null shows the cards, {"groom": true} the strands (scripts/_ep_cards.json / _ep_strands.json). New l3_eyes/face_shot.sh for face-distance open/closed.
**Measured:** none; eye gates not run on the cards.
**Visual verdict:** not decided, David's call. _blink113.jpg (= _lashcmp113.jpg): left our strands, right stock mesh; rows close-up open, close-up closed, face distance open, face distance closed. Stock: closed eye shows whole lashes with no broken dashes and reads as lashes at face distance, but in clumps with gaps, longer and thicker than his; open eye has heavier strokes over the eye white at the nose end of his left eye. Strands: finer and subtler open, broken dashes closed in close-up, nearly invisible closed at face distance.
**Open:** stock cards cannot be thinned or evened further in the texture alone (the card layout sets the clumps); next step if chosen is editing the card mesh on the copy.

## Eye pass 114: David's reference eye photo beside ours (2026-12-04)
**Changed:** nothing; comparison only. _eyecmp114.jpg: David's reference photo (top) and our left eye at the same framing (Unreal, fit54u copy, strands).
**Measured:** none.
**Visual verdict:** far from the reference. Gaps: skin has no pores, creases or colour variation (our own flat skin material, not MetaHuman's detailed skin shader); lower lid rim has no thickness or wet pink margin; lashes are short black flecks vs long fine tapered lashes; cornea shows one dot highlight vs room reflections, iris fibres too bright and orange, hard iris edge; eye white grey with hard glossy patches; inner corner flat; upper-lid fold edge hard; render grainy.
**Open:** the reference differs from current targets (brighter whites, longer lashes, taller opening); asked David whether it is a quality bar only or also the look.

## Eye pass 115: preset MetaHuman check, comparison only (2026-12-04)
**Changed:** nothing of ours. The MetaHumanCharacter plugin ships 29 preset characters (Optional/Presets) plus stock grooms: 6 lash sets (3 short: S_Fine, S_Sparse, S_Thin), 18 brow sets, hair, peach fuzz. Copied preset "Kelvin" to /Game/TwinPreset/Kelvin and spawned its preview actor (label PresetMH, x=150, transient) in the review level: scripts/mh_presets_list.py, mh_preset_spawn.py, mh_preset_info.py, l3_eyes/preset_shot.sh.
**Measured:** none.
**Visual verdict:** _eyecmp115.jpg (ours left, Kelvin right; face, then left eye). The unedited preset is far ahead of ours on skin (pores, colour variation, peach fuzz, MetaHuman skin shader with 2K synthesized textures), lid rim thickness, lashes (strand groom Eyelashes_S_Sparse: fine tapered whole hairs), brows (Eyebrows_M_Wide). Its eye white shows the same hard-edged glossy patches as ours, so that fault is in the stock shader/scene, not our edit. Only Kelvin rendered; picked by name and skin texture, the other 28 not viewed in 3D.
**Open:** preview actor only (no cloud build tried: full build needs Epic auto-rig and texture download). Next: put the stock skin shader + synthesized textures, stock lash groom and peach fuzz on the fit54u copy, tinted/edited to David.

## Skin pass 116: MetaHuman skin shader on David's head, first test (2026-12-04)
**Changed (review scene only, component override; assets and fit54t untouched):** scripts/mh_skin_borrow.py puts the preset preview actor's head skin material (MetaHuman skin shader MI_Skin_Head_UI_LOD0 with Kelvin's synthesized Basecolor/Normal/Cavity + micro detail maps) on our head slot. {"on": false} restores M_DavidSkin. The material is transient: it exists only while the Kelvin preview actor (PresetMH) is open.
**Measured:** none.
**Visual verdict:** not passed, test only. _eyecmp116.jpg (face, left eye): pores, creases and colour variation now show on David's shape and the eye area reads as skin. Wrong: it is Kelvin's skin (tone darker and more yellow, beard shadow, painted brow shape, no hair shading on the scalp); a glossy pink sheet shows along the lower lid (tear-duct piece or wet lid-rim region under the new shader, not yet traced).
**Open / next:** own persistent material instance of the stock skin shader with David's colour map as Basecolor, keeping stock normal/cavity/micro detail; trace the pink sheet; then stock short lash groom + peach fuzz.

## Skin pass 117: own saved MetaHuman skin material with David's colour map (2026-12-04)
**Changed (review scene, component override; fit54t and fit54u mesh assets untouched):** /Game/Twin6Groom/MI_DavidSkinMH = material instance of /MetaHumanCharacter/Materials/MI_Skin_Head_UI_LOD0 (stock skin shader), all Kelvin-preview parameters copied, Basecolor = T_DavidSkin (our colour map), Normal + Cavity = the preset's generated 1024 px maps saved as our own textures (/Game/Twin6Groom/MHSkin; dumped via render target because the generated textures have no source data: scripts/mh_skin_texdump.py -> l4_skin/MH_Normal.png, MH_Cavity.png), stock tiling micro-detail kept. scripts/mh_skin_own.py. No longer depends on the preset preview being open. Animated wrinkle maps not carried over (placeholders).
**Measured:** none (eye gates not rerun; skin changed around the eye so earlier numbers are stale).
**Visual verdict:** not passed. _eyecmp117.jpg: David's own tone and painted brows/hairline are back, with pores and fine creases over them; reads as skin at face distance and in close-up. Wrong: normal/cavity are Kelvin's (his forehead lines and nasolabial creases, 1024 px so soft in close-up); skin is shinier than before on forehead and nose; a glossy pink patch under the lower lid toward the nose (not traced); groom_ue_skin.py will reset the slot to M_DavidSkin if rerun.
**Next:** trace the pink patch; tame shine; then stock short lash groom + peach fuzz; rerun eye gates.

## Skin pass 118: pink patch traced, shine tamed (2026-12-04)
**Changed (review scene, component overrides):** tear-duct blend piece (cartilage slot) hidden (M_Hide) via scripts/mh_slot_probe.py; MI_DavidSkinMH Roughness Global Multiply 1.18, Specular Global Multiply 0.75.
**Cause of the pink patch:** the cartilage piece. On the fit54u copy it lies as a sheet over the lower lid toward the nose, not only in the inner corner; with the old flat skin it blended in, against the detailed skin it shows (flat pink with old material, wet sheet with the new one). Hidden for now; proper fix is reseating that mesh into the inner corner (same method as the tear line, l3_eyes/edge_follow.py).
**Measured:** none; eye gates stale.
**Visual verdict:** not passed. _eyecmp118.jpg: patch gone, lower lid reads with a thin moist rim; forehead/nose shine reduced to about the earlier level. Still: Kelvin's crease pattern, soft 1024 px detail in close-up, eye-white patches, lashes.
**Next:** stock short lash groom (Eyelashes_S_Fine / S_Sparse / S_Thin) on the copy, peach fuzz, reseat cartilage, rerun eye gates.

## Eye pass 119/120: stock MetaHuman strand lash grooms on David's head (2026-12-04)
**Changed (review scene; fit54t, fit54u assets and stock assets untouched):** the three short stock lash grooms (Eyelashes_S_Sparse, S_Fine, S_Thin; real strand grooms, not the head's lash cards tested in pass 113) bound to the fit54u head through the plugin's groom source head SKM_Groom_Head_Legacy02 (bindings /Game/Twin6Groom/MHStock/MHLash_*_Binding) and put on the GroomLashes actor: scripts/mh_stock_groom.py (create, then assign; {"restore": true, "own": "David_Lashes"} puts our strands back). Scene currently on S_Fine, material M_DavidHair.
**Measured:** none; eye gates not rerun.
**Visual verdict:** not passed. _eyecmp120.jpg (S_Sparse | S_Fine | S_Thin; open, half, full blink), _eyecmp119.jpg (S_Fine: left eye open/closed, face distance open/closed). All three follow the lid through the blink and close to one continuous line: no broken dashes, which our own strands never achieved. S_Fine: shortest, reads as a soft dark line under the upper lid, almost no lower lashes -> closest to David's short subtle lashes; in close-up single hairs do not resolve (soft band). S_Sparse: single hairs visible, lower lashes clearly visible (more than David). S_Thin: too long and dense. Closed-eye line at face distance is heavier on David's left eye than right.
**Next:** eye gates on S_Fine; peach fuzz; reseat tear-duct piece.

## Eye pass 121/122: eye gates on the new skin with stock lash grooms (2026-12-04)
**Changed:** scripts/eye_params.json "cartilage": {"off": true} (tear-duct piece hidden, see pass 118). Gates run twice: 121 with Eyelashes_S_Fine, 122 with Eyelashes_S_Sparse. Limits unchanged. Scene left on S_Fine.
**Measured (one eye, David's right):** cornea PASS, iris PASS (L 7.86, pupil darker by 7.8), lid shadow PASS, tear line PASS (continuity 0.75).
Sclera FAIL both: unevenness 9.57 (Fine run) / 9.31 (Sparse run), limit 9; L 40.1, 6.7 below skin, passes.
Lashes FAIL both. S_Fine: coverage 1% (min 70%), layer effect 0.0001 -> on the open eye the Fine set is practically invisible (it sits under David's lid fold; it shows only as the dark line when the lid closes). S_Sparse: coverage 100%, stroke width p50 0.07 / p90 0.09 mm pass, lower-lash width 0.09 pass, but loose pieces 0.33 (fail) and 7.05 pieces per mm of lid (fail): separate hairs, the upper ones poke out above the lid fold and the lower ones are long.
**Visual verdict:** not passed. _eyecmp122.jpg. Correction to pass 119/120: "Fine reads as a soft dark line" was the lid shadow; its hairs do not show on the open eye. Sparse hairs are the right quality (fine, tapered, whole) but wrong for David: roots sit where a stock lid is, so upper hairs come out above his fold, and lower lashes are too visible.
**Next:** make an edited copy of a stock lash set: drop lower lashes, keep upper hairs that emerge under the fold, shorten; needs the stock strands read out of the groom asset. Then peach fuzz, tear-duct piece.

## Eye passes 127 and 129: own lashes bound through MetaHuman's groom head (2026-12-05)
Notes for these passes were written to the wrong copy of this file and lost; rewritten here in short.
**Done (fit54u copy):** own lash strands carried onto MetaHuman's groom source head and bound the stock way (`l5_groom/lash_to_groomhead.py`, `l3_eyes/lash_mh_pass.sh`); tips kept under the lid fold, roots evened. Broken closed-eye lashes gone; lashes follow blink and six expressions.
**Gates (129, limits unchanged):** cornea, iris, lid shadow, tear line pass. Fail: sclera unevenness 9.28 (limit 9); lash coverage 52% (min 70%); stroke width p90 0.20 mm.
**Skin pass 130:** stock peach fuzz tested, no visible difference, not kept. Tear-duct piece still hidden.
**Paused** on David's instruction in favour of the Kelvin-base route below.

## Preset pass 131: Kelvin preset moved to David's face shape (2026-12-05)
**David's decision:** run the Kelvin-based build now; lash, peach-fuzz and tear-duct work paused. Preset is a foundation only; `fit54t` untouched.
**Done (copy only, `/Game/TwinPreset/Kelvin_David`):** copy of plugin preset Kelvin; David's shape brought in with MetaHuman's DNA import (`ImportFromFaceDna`, whole rig not imported). `scripts/mh_kelvin_david.py`.
**Visual verdict:** not passed. David said it "looks messed up". Kelvin's skin, brows, hair, beard on David's shape; stock lashes come out through the lid fold.

## Preset pass 132: Kelvin base dressed as David, shape match measured (2026-12-05)
**Measured (`l3_eyes/preset_shape_err.py`):** Kelvin copy vs fit54u, skin paired by UV, rigid aligned: front face p50 0.23 / p95 0.42 / max 0.63 mm; lids max 0.51 mm. The import copied the shape; my first guess (model fit distorting it) was wrong and was corrected to David.
**Done (preview only, `scripts/mh_kd_dress.py`):** beard/mustache/Kelvin hair and brows hidden, head skin given MI_DavidSkinMH, our hair groom kept. _eyecmp132.jpg.
**Visual verdict:** not passed. Same outline and eye opening as the current twin. Gains: whole fine lashes, lid rim, cleaner eye whites. Faults: our brow hairs do not show, hairline hairs partly buried, skin darker, lashes through the lid fold, blink untested.
**David:** "Shape is right, continue" (on the Kelvin base).

## Preset pass 133: Kelvin copy rigged and built with Epic's online step (2026-12-05)
**Done (copy only):** Epic online auto-rig (joints and blend shapes) returned in 24 s; texture sources downloaded (2k); `BuildMetaHuman` (Cinematic) succeeded -> `/Game/TwinPreset/Built/KelvinDavid/BP_KelvinDavid` (109 assets, saved). `scripts/mh_kd_build.py`, `scripts/mh_kd_save.py`.
**Not checked yet:** no render of the built character; whether Epic's rig kept the shape; blink/expressions; still Kelvin's beard, brows, hair, skin tone.
**Machine:** C: ran full during the build (172 MB free). Freed by deleting editor autosaves of preset copies, the Epic installer, four old test .blend files (test_v12, test_Hair_S_*), crash dumps. 2.4 GB free now.

## Preset pass 134: built Kelvin base dressed as David, blink (2026-12-05)
**Done (level only; built assets not edited):** `BP_KelvinDavid` spawned as "BuiltMH" (`scripts/mh_kd_spawn.py`); Kelvin's beard, mustache, hair, brows hidden; our hair and brow grooms bound to the built face mesh through the fit54u head (`/Game/TwinPreset/Bind/*_Built`); baked head colour map swapped for David's on the component (`scripts/mh_bm_dress.py`); blink driven through Epic's rig (`scripts/mh_kd_pose.py`, `l3_eyes/built_shot.sh`).
**Measured:** built face vs fit54u unchanged after Epic's rigging: front face max 0.63 mm, lids max 0.51 mm.
**Finding:** MetaHuman's own build hides the cartilage (tear-duct blend) slot with M_Hide, as we do on the twin. So hiding it is the stock behaviour, not a gap.
**Visual verdict:** not passed. _eyecmp134.jpg. Our brows and hair sit and show correctly on the built character. Blink closes fully on both eyes with whole lashes. Faults: skin darker, more contrasty and shinier than the twin (forehead, nose); closed lids show a hard dark crease line, and David's left eye has a bump at the inner corner when closed; a few lash hairs stand up through the fold; lashes longer than David's; eyes sit in more shadow. Gates not run on it. Expressions beyond blink not tested.
**Next:** skin tone/shine to match the twin, closed-lid crease and inner-corner bump, lashes (our short set bound to the built face), six expressions, eye gates.

## Preset passes 135-136: built Kelvin base, skin shine, our lashes, six expressions (2026-12-05)
**Done (level only):** head skin made 18% rougher, 25% less reflective, 12% lighter, contact shading reduced (`scripts/mh_bm_skin.py`); stock "Sparse" lashes hidden and our short lash groom bound to the built face through MetaHuman's groom reference head (`scripts/mh_bm_dress.py`, `/Game/TwinPreset/Bind/David_LashesMH_Built`); six expressions through Epic's rig (`l3_eyes/built_expr.sh`).
**Measured (`l3_eyes/skin_cmp.py`, Lab L, twin vs built):** forehead 61 vs 59, cheeks 57/55 vs 53/48, nose 59 vs 54; highlight spread on nose 5 vs 7 (was 12). Still darker, mostly on David's left cheek.
**Visual verdict:** not passed. _eyecmp136.jpg. Our lashes follow the built lids in blink and all six expressions; none through the fold. Stock Sparse did poke through (pass 135). Faults: brows-down pose shows a pale crease line across the nose bridge and puckered inner corners (twin is clean there); inner-corner bump on David's left eye is in both versions, so it is in the fit54u shape; closed-eye lashes sit slightly below the lid line; skin still darker on one side. Eye gates not run.
**Next:** trace bridge crease (Kelvin's wrinkle maps vs rig), fix the corner bump in the shape, even the skin light, run eye gates.

## Preset passes 138-139: Kelvin's lashes on David's fold; Kelvin's lid shape on David's face (2026-12-05)
**Request:** David: "can we just re-use kelvin's eye style", then "i feel like his lid shape is more realistic though".
**138 (level only, built Kelvin base, David's own lid fold):** stock eye materials restored (`scripts/mh_bm_eyes.py` stock=true); stock "Sparse" lashes shown at length 1.0 / 0.6 / 0.35 (`scripts/mh_bm_lash.py`). _bl138.jpg. A few hairs still stand up through the fold in half and full blink at every length; 0.35 open eye is near the short, subtle target.
**139 (new copy `/Game/TwinPreset/Kelvin_Lid`, preview, not built):** `l3_eyes/kelvin_lids.py` blends the stock Kelvin lid shape into fit54u (weight 1 within 15 mm of each eyeball centre, 0 at 30 mm, eyeball centres aligned) -> `dna_fit54v`; imported with ImportFromFaceDna (SUCCESS). Lids move p50 3.7-3.9 mm, max 6.7 mm from the accepted shape.
**Visual verdict:** not passed, first look. _kl139.jpg. Lashes sit on a visible lid edge, none through a fold; eye open with a clear crease. It is a likeness change (taller, rounder eyes). Still Kelvin's skin, beard, brows, hair; no build, blink, expressions or eye gates.
**Next:** David picks the lid shape; then build the chosen copy, dress as David, blink/expressions, eye gates. fit54t and the current twin untouched.

## Preset pass 140: both lid shapes built and dressed as David, side by side (2026-12-05)
**Done:** `/Game/TwinPreset/Kelvin_Lid` (fit54v = fit54u + Kelvin lids) auto-rigged, textures downloaded, built to `/Game/TwinPreset/Built/KelvinLid`; spawned as "BuiltMH", David's hair, brows and colour map on, Kelvin's stock eye materials and stock "Sparse" lashes at full length; blink through Epic's rig. Left side of the sheet is the KelvinDavid build (own fold) with stock lashes at 0.35 length (pass 138).
**Visual verdict:** not passed. _eyecmp140.jpg. Kelvin lids: lashes whole and on the lid edge in open, half and full blink, none through a fold; lids close cleanly; no inner-corner bump. Own fold: hairs through the fold in half/full blink, corner bump on David's left eye. Faults on the Kelvin-lid build: skin shinier than the left (shine settings not re-applied after the colour-map swap), lower lashes longer than David's, eyes read rounder than his photos. Eye gates, six expressions not run.
**Machine:** C: is full (under 150 MB free). Cause: the editor's memory use grew the Windows page file to 35 GB. Unreal's cache was pruned to keep going.
**Next:** David picks the lid shape; free disk before further builds.

- 2026-12-05 David on the side fade in Unreal: "Fade reads natural". Approval of the side fade only (not top front, hairline or the rest of the hair).
- 2026-12-05 David sent three photos of his real eyes: "they feel closer to kelvins tbh"; "both my eyes are diff sizes -- so use my right (your left) one"; "dont aim for complete exactness. just they style of my eye is fine. you can infer where is needed". Kelvin lid shape taken forward, opening narrowed toward his photos (fit54w, experiment copy).

### Pass 141 (2026-12-05) Kelvin lids, opening narrowed toward David's right eye (fit54w, /Game/TwinPreset/Kelvin_LidW, built KelvinLidW)
**Changed:** kelvin_lids.py gained a vertical scale of the Kelvin lids about the eye centre (upper 0.78, lower 0.9), same 15-30 mm blend; DNA fit54w from fit54u; imported, rigged, textured and built as a separate copy. Dressed as David (hair, brows, colour map, shine settings), Kelvin eye materials, stock Sparse lashes at 0.6 length.
**Visual verdict:** not passed. _kw141.jpg (David's direct-gaze photo; face open/closed; eyes open, half, full blink). Opening narrower than pass 140, lid edge visible, lashes whole on the lid edge through the blink, lids close cleanly. Faults: no visible upper-lid crease (photo has a low one); pale skin patches above and around the lids (David's colour map on moved lid skin); David's left eye smaller and lower than his right (right eye not mirrored yet); iris lighter brown than the photo.
**Not run:** eye gates, six expressions, post-build shape measurement.
**Next:** David's read of the lid style; then crease, pale patches, mirror the right eye, gates and expressions. fit54t and the current twin untouched.

### Pass 142 (2026-12-05) Kelvin lids: low crease, right eye mirrored, eye-surround colour, darker iris (fit54x, /Game/TwinPreset/Kelvin_LidX, built KelvinLidX)
**Changed:** kelvin_lids.py: low upper-lid crease (0.7 mm) and David's right eye mirrored onto his left by exact UV pairs (moved p50/max 0.69/2.81 mm); DNA fit54x; imported, rigged, built. Separate colour map `/Game/Twin6Groom/T_DavidSkinX` (`l5_groom/skin_eyes_x.py`: eye surround evened, crease line painted); stable `T_DavidSkin` untouched. Iris darkened at level runtime (`scripts/mh_bm_iris.py`). Kelvin stock eye materials, stock "Sparse" lashes at 60% length. `mh_bm_eyes.py` now toggles the stock lash groom for the lash gate (first gate run measured no lash layer because it toggled the hidden custom set).
**Visual verdict:** not passed; David has not seen it. _kw142.jpg, _bexpr142.jpg. Pale patches gone; lids close cleanly, lashes whole on the lid edge in blink and six expressions. Faults: the crease reads as a soft pale ridge, not a crisp fold, and stays as a band on the closed lid; David's left eye still sits about 2 mm lower than his right (eyeball position not mirrored, only lid shape); brows-down pose still shows the crease line across the nose bridge and puckered inner corners (as pass 136); iris still reads mid-dark with a large reflection.
**Measured (eyegate142, David's right eye, limits unchanged):** cornea, sclera (unevenness 6.6, limit 9), tear line (continuity 0.64, min 0.6) pass. Lash coverage 97% (min 70%), widths pass; lashes fail on broken-fragment area 0.40. Iris fails: mean L 12.7 (range 5-12; median 3.1), unchanged by the darker iris setting, so reflection-driven. Lid shadow fails: darkens the eye white by 0.92 L (min 1).
**Shape (`l3_eyes/preset_shape_err.py ... fit54x`):** built face vs fit54x DNA: front face p50/p95/max 0.21/0.39/0.56 mm; lids max 0.38 (L) / 0.42 (R) mm. Vs David's captured lids (fit54u): p50 3.4, max 6.3 mm, the intended Kelvin-lid change.
**Next:** David's read; crisper crease (geometry + normal), bridge crease in brows-down, lash fragments. fit54t and the current twin untouched.

### Pass 143 (2026-12-05) Crisp crease as texture detail on the Kelvin-lid copy (KelvinLidX, level only)
**Changed:** `l5_groom/crease_maps.py`: thin groove line along the crease (1 to 2.5 mm above the lid margin, most of the lid width, mirrored by UV) written into a copy of the built head's baked normal map (`/Game/Twin6Groom/T_DavidNormXc`, groove 0.28 mm) and into the colour map (`T_DavidSkinXc`, 28% darker line); the soft painted line from pass 142 removed. Set on the level actor through `mh_bm_skin.py` ("Normal Baked", "Basecolor Baked"); built assets and stable textures untouched.
**Visual verdict:** not passed; David has not seen it. _kw143.jpg. Open eye: a fine low crease over most of the lid, close to the style of his right-eye photo. Faults: in half and full blink the line stays as a drawn arc on the lid (static texture, does not fade as the lid unfolds), with a small kink at the inner end.
**Not rerun:** eye gates and six expressions (crease only changes lid skin). **Next:** bridge crease in brows-down, lash fragments.

### Pass 144 (2026-12-05) Crease fades with the blink; bridge wrinkle softened (KelvinLidX, level only)
**Changed:** (1) `l5_groom/crease_blink.py`: the opposite of the crease groove written into a copy of the head's wm1 animated normal delta (`T_DavidWM1Xc`); the head material adds wm1 inside its blink mask as the rig's blink rises, so the groove flattens as the lid closes. Colour line cut from 28% to 14%. (2) Bridge crease traced: it is Kelvin's authored brows-down wrinkle (wm2 normal delta + cm2 colour delta), not geometry. `l5_groom/wrinkle_soften.py` scales both to 25% over the bridge and inner corners (`T_DavidWM2Xc`, `T_DavidCM2Xc`). All set on the level actor via `mh_bm_skin.py`; built assets untouched.
**Visual verdict:** not passed; David has not seen it. _kw144.jpg, _bexpr144.jpg. Closed lid: no drawn arc, only a faint soft line. Brows-down: no pale line across the bridge; a mild soft fold remains. Faults: the crease does not fade in look-down (lid lowers without the blink control); a small dark nick sits near David's right inner brow in brows-down; open-eye crease is softer than pass 143.
**Measured (eyegate144, David's right eye, limits unchanged):** cornea, sclera (unevenness 6.6, limit 9), tear line (0.70, min 0.6) pass. Lashes: coverage 95% (min 70%), widths pass; fail on broken-fragment area 0.38. Debug view: the hairs are whole; at 0.07 mm they are about 2 px in the gate view and the on/off mask breaks them into dots, so this is the check's resolution, not broken hairs. Limit not changed. Iris fails: mean L 13.1 (range 5-12), median 3.0. Lid shadow fails: 0.69 L (min 1).
**Next:** David's read; iris reflection and lid shadow; crease in look-down.

### Pass 145 (2026-12-05) Iris, lid shadow, crease no longer an outline (KelvinLidX, level only)
**Changed:** (1) Iris check fixed, limit unchanged: on the narrower lid the measured iris sectors reached onto upper-lid skin (L 50), which read as "iris 13". `gates/eye_layer_gates.py` now measures only below the lid line. Real value was 2.7, too dark (range 5-12). The built eye uses a baked iris colour texture, so the colour settings did nothing; copies of it brightened 2.2x (`T_DavidIrisLXa/RXa`) are set on the level actor. (2) Lid shadow `ShadowMultiply` 0.25 -> 0.5. (3) Crease (`crease_maps.py` new args .28 .3 .05 .5 .8 1.1): colour line 14% -> 5%, sits about 0.5 mm lower, fades out over the inner half of the lid so it no longer closes into an outline; blink fade kept.
**Visual verdict:** not passed; David has not seen it. _kw145.jpg, _bexpr145.jpg. Crease no longer reads as a drawn outline in the six expressions or the blink; open eye shows only a faint fold on the outer half, softer than his photo. Iris is dark brown with visible colour. Faults: small dark nick near David's right inner brow in brows-down; mild bridge fold in brows-down; left eye about 2 mm lower.
**Measured (eyegate145, David's right eye, limits unchanged):** cornea, iris (L 5.8), sclera (unevenness 6.6, limit 9), lid shadow (1.18, min 1), tear line (0.77) pass. Lashes: coverage 96% (min 70%), widths pass; broken-fragment area still fails (0.37): hairs are whole but about 2 px wide in the check view.
**Next:** David's read on the eyes; brow nick; left eye height.

### Pass 146 (2026-12-05) Kelvin lids: upper lid arched, lower lid flattened (fit54y, /Game/TwinPreset/Kelvin_LidY, built KelvinLidY)
**Why:** David: "the eyelids should be concave up but right now they look flat / concave down", "it doesnt HAVE to be a narrow opening", "use good judgement ... you dont need to make it too sterotypical".
**Changed:** `l3_eyes/kelvin_lids.py` (env `LIDLINE=1`, args `15 30 1.3 0.3 fit54y 0.7 1`): lid heights now scale about the tilted line through the two eye corners instead of a level line through the eye centre; upper lid x1.3, lower lid x0.3. Eye-edge height above the corner line at mid-lid 5.1 -> 6.6 mm, lower lid depth 4.0 -> 2.4 mm. New DNA fit54y, imported, rigged, built as a separate copy; dressed in the level with the pass-145 skin, crease, iris (Xe) and lash settings. fit54x/LidX, fit54t and the current twin untouched.
**Visual verdict:** not passed; David has not seen it. _kw146.jpg (middle row new, bottom row pass 145). David's right eye: upper lid edge arches over the iris, lower lid close to straight. Faults: his left eye still reads smaller, lower and drooping at the outer corner; the opening is still narrower than in his photo; iris still browner than the photo; crease barely visible.
**Not run:** eye checks, six expressions, look-down, shape measurement on the LidY build.

### Pass 147 (2026-12-05) Kelvin lids: more arch, lower lid near straight, left lids raised, near-black iris (fit54z, /Game/TwinPreset/Kelvin_LidZ, built KelvinLidZ)
**Why:** pass 146 change too small to read at face distance (3D Modeling); David: opening need not be narrow, use good judgement.
**Changed:** `kelvin_lids.py` `LIDLINE=1 LUP=1.0 ... 15 30 1.5 0.1 fit54z 0.7 1`: upper lid x1.5, lower lid x0.1 about the corner line (eye-edge mid-lid height 5.1 -> 7.4 mm, lower depth 4.0 -> 1.8 mm vs fit54x); new `LUP`: mirrored left lid opening 1 mm higher than its eyeball (David's left eyeball is about 2 mm lower; eyeball and joints not moved). Iris texture `T_DavidIrisLXg/RXg` (pass-145 base desaturated 15%, x0.75; a darker Xf was tried and read as a black disc with no pupil). `scripts/kw_build.sh` runs DNA -> import -> rig -> build -> dress -> render. Superseded LidY build and Unreal autosaves (6.3 GB) deleted for disk; fit54x/LidX, fit54t, current twin untouched.
**Visual verdict:** not passed; David has not seen it. _kw147.jpg (middle row new, bottom row pass 145), _bexpr147.jpg, _eyegate147.jpg. Upper lid edge arches over the iris, lower lid close to straight, both eyes near level; iris reads near black with the pupil just visible; no crease outline in blink or the six expressions. Faults: eye whites read grey (in the upper lid's shadow); crease barely visible on the open eye; David's left eye still a little smaller; brow nick in brows-down not addressed.
**Measured (eyegate147, David's right eye, limits unchanged):** cornea, tear line (0.64) pass. Iris FAIL: L 2.4 (range 5-12), chosen by eye against the photo. Sclera FAIL: L 36.3, 14 below skin; unevenness 5.2 (limit 9) passes. Lid shadow FAIL: 0.52 (min 1). Lashes: coverage 100% (min 70%), widths pass; broken-fragment area FAIL 0.28 (whole hairs, about 2 px wide in the gate view).
**Shape (`preset_shape_err.py`):** built vs fit54z: front face p50/p95/max 0.23/0.42/0.61 mm; lids max 0.42 (L) / 0.46 (R) mm. Vs captured lids (fit54u): p50 3.2-3.4, max 7.0 mm (intended lid change).

### Pass 148 (2026-12-05) Eye whites brightened, iris dark brown with a visible pupil, clearer low crease (KelvinLidZ, level only; no rebuild)
**Why:** pass 147 faults (grey eye whites, crease barely visible) and 3D Modeling's notes: iris a featureless black disc in the wide-eyed pose, David's left eye still smaller.
**Changed (level actor only, via `_bmi.json` / `_bms.json`):** (1) Eye whites: the eye-white colour is a baked texture on this build (the "Sclera Color Multiply" setting did nothing); copies brightened 1.2x (`T_DavidScleraLZb/RZb`) set as "Sclera Basecolor Baked". 1.35x was tried and read brighter than skin with unevenness 8.3. (2) Iris: `T_DavidIrisLXi/RXi` (pass-145 base desaturated 20%, x1.25), replacing Xg. (3) Lid shadow `ShadowMultiply` 0.5 -> 0.6 (0.8 tried: dims the cornea highlight further). (4) Crease regenerated on the fit54z lids: `crease_maps.py fit54z ... .4 .3 .10 .35 .8 1.1` normal groove 0.4 mm (`T_DavidNormZc`) and blink fade (`T_DavidWM1Zc`); the regenerated colour map (`T_DavidSkinZc`) put a pale dome on the closed lid, so the pass-145 colour map stays.
**Left eye, measured not fixed:** the two lid openings are the same size in the mesh (27.3 x 9.7 mm, mirrored). In the render his left iris sits about 1.3 mm lower (eyeball position, captured asymmetry), which is what still reads as different. Moving the eyeball needs a rig change; not done.
**Visual verdict:** not passed; David has not seen it. _kw148.jpg (middle row new, bottom row pass 147), _bexpr148.jpg (framing low: brows cropped, look-down partly cut), _eyegate148.jpg. Eye whites read white, not grey; iris dark brown with pupil visible in the wide-eyed pose, a little lighter than the photo at face distance; crease reads as a soft low fold at face distance. Faults: up close the crease is a thin drawn line; in the wide-eyed pose the lid shadow on his left eye has a jagged edge across the iris; brow nick in brows-down not addressed; left eye lower.
**Measured (eyegate148, David's right eye, limits unchanged):** iris PASS (L 6.3, pupil darker by 6.3). Sclera PASS (L 46.2, 4.6 below skin, unevenness 7.7 vs limit 9). Tear line PASS (0.77). Cornea FAIL: no highlight above the brightness threshold (peak 214 vs 225; the stronger lid shadow dims it). Lid shadow FAIL: 0.14 (min 1); this reading is unstable, 1.11 and 0.12 on two runs at the same 0.8 setting, cause not traced. Lashes: coverage 97% (min 70%) pass; broken-fragment area FAIL 0.30 (whole hairs, about 2 px wide).
**Not rerun:** shape measurement (geometry unchanged since pass 147).

### Pass 149 (2026-12-05) Left eyeball raised part-way, crease softened, expression sheet reframed (new copy /Game/TwinPreset/Kelvin_LidZa, built KelvinLidZa)
**Why:** pass 148 faults; 3D Modeling: level the eyes on a copy without forcing exact symmetry, reframe the expression sheet.
**Changed:** (1) In the DNA the left eyeball sits 1.8 mm lower (and 1.7 mm further forward) than the right. `dna_fit54za_neutral.npz` = fit54z plus the left eyeball meshes (all LODs) raised 0.9 mm, half the difference; head and lids unchanged; imported, rigged and built as a new copy with `kw_build.sh za LidZa 149`. In the render the left iris's lower edge sits 4 px (about 0.6 mm) higher and the visible iris area of the two eyes is now equal (5377 vs 5401 px; was 5798 vs 5310). The built eyeball position was not measured in 3D. (2) Crease: groove 0.32 mm deep, 0.5 mm wide (was 0.4 / 0.3) `T_DavidNormZd`, `T_DavidWM1Zd`. (3) Brow nick: bridge wrinkle softening widened and cut to 15% (`T_DavidWM2Zd`, `T_DavidCM2Zd`); the nick did not change, so it is not from those maps; cause not found. (4) `built_expr.sh` takes `BFOV`/`BCROP`; sheet now shows brows and look-down. (5) Disk: superseded KelvinLidX build, character, bindings and the unused Zc textures deleted (2.5 GB free after the new build). The first render of the new build showed Kelvin's stock skin (dress scripts ran before the build had settled); re-applied and re-rendered.
**Visual verdict:** not passed; David has not seen it. _kw149.jpg (middle row new, bottom row pass 148), _bexpr149.jpg, _eyegate149.jpg. The jagged lid shadow on his left eye in the wide-eyed pose is gone; no drawn crease line up close. Faults: the crease is now very faint on the open eye at face distance, and shows as a faint arc on the closed and look-down lid; brow nick in brows-down still there; his left eye still sits a little lower (kept on purpose, as in his photo).
**Measured (eyegate149, David's right eye, limits unchanged):** iris PASS (L 6.3). Sclera PASS (L 46.4, unevenness 7.5 vs limit 9). Tear line PASS (0.71). Cornea FAIL: highlight peak below the 225 threshold (lid shadow layer dims it). Lid shadow FAIL 0.82 (min 1); the reading swings between runs (0.12 to 1.11) because it is averaged over the eye-white mask, which mostly lies outside the shaded band; check not changed. Lashes: coverage 97% (min 70%) pass; broken-fragment area FAIL 0.33 (whole hairs, about 2 px wide).
**Not run:** post-build shape measurement on KelvinLidZa (head and lid input identical to pass 147; the FBX-to-points step was not rerun).

### Pass 150 (2026-12-05) Brow nick traced; crease set between 148 and 149 (KelvinLidZa, level materials only)
**Why:** 3D Modeling: find the brow nick, then settle the crease judged at face distance first.
**Brow nick, traced not fixed:** close-up in brows-down (_nick150.jpg: current maps / all animated wrinkle maps flat / baked normal flat as well): the nick is identical in all three, so it is not a texture. It is a skin fold about 1 mm long, 6 mm inside and 3.5 mm above his right inner eye corner, made by the rig's brows-down on this face. The neutral mesh there is regular (no collapsed edges; edges 0.96 to 1.83x the captured length, it lies in the fade-out of the lid blend). Not tested: lower brow-down strengths, stock Kelvin, a relaxed mesh.
**Crease:** normal groove 0.5 mm deep, 0.5 mm wide (`T_DavidNormZe`, blink fade `T_DavidWM1Ze`; 148 was 0.4/0.3, 149 0.32/0.5) plus a soft darker band along it in the colour map, up to 15% (`T_DavidSkinZe` = the pass-145 colour map times the band). My first import of the blink-fade map had the wrong colour setting and tore the closed lid; re-imported as linear.
**Visual verdict:** not passed; David has not seen it. _kw150.jpg (middle row new, bottom row 149), _bexpr150.jpg, _eyegate150.jpg. Open eye: a soft low fold above both lids, visible in the eye row, softer than his photo; at full face distance it is still hard to see. Faults: closed and look-down lids show a pale dome under a faint arc (the colour band does not fade with the blink); brow nick unchanged.
**Measured (eyegate150, David's right eye, limits unchanged):** iris PASS (L 5.8). Sclera PASS (unevenness 7.3 vs 9). Tear line PASS. Cornea FAIL (no highlight above 225). Lid shadow FAIL 0.17 (min 1; unstable reading, see 149). Lashes: coverage 97% pass; broken-fragment area FAIL 0.34.
**Not run:** shape measurement (geometry unchanged since 149).

### Pass 151 (2026-12-05) Cornea highlight passes; crease band fades with the blink (KelvinLidZa, level materials only)
**Why:** 3D Modeling: cornea highlight, and a crease that reads at face distance whose darker band fades with the blink. Brow nick left as decided.
**Changed:** (1) Cornea: `Cornea Roughness` 0.075 -> 0.03 on the eyeballs (`_bmi.json`); lid shadow unchanged at 0.6. (2) Crease colour band moved into the blink: `crease_cm1.py .45 1.0 6` writes the band into the colour map (`T_DavidSkinZf`, up to 15% darker) and its opposite into a copy of the built CM1 animated colour map (`T_DavidCM1Zf`), which the head material adds inside its blink mask. (3) Bug found in `crease_maps.py`: the crease mask also contained two large patches far from the lid in UV space (around 170,303 and its mirror in the 2048 map, 349x363 px) and a small detached piece at the inner end (the earlier "kink"); the mask now keeps only the main lid piece. Checked afterwards (my first answer, scalp, was wrong: it came from a bounding box, not the patch itself): the far patches are a separate UV island whose 36 mesh points sit at the eye, at lid-margin height (x -0.1 to -4.1 cm, height 160.8-161.6, depth 10.7-11.3; one point elsewhere), i.e. the inner face of the lid behind the lid edge. Pass 150's colour map darkened that island by up to 10% (26/255), the 143-149 maps by up to 2%; the groove was pressed into the same mask in the skin-detail map by construction (mask 221190 px before, 12940 px now). By eye, the lid edges in the 150 and 151 open-eye rows look the same; no isolated render of that island was made. Pass 151's maps leave it untouched. Groove 0.5 mm deep, 0.5 mm wide (`T_DavidNormZf`, blink fade `T_DavidWM1Zf`).
**Visual verdict:** not passed; David has not seen it. _kw151.jpg (middle row new, bottom row 150), _bexpr151.jpg, _eyegate151.jpg. Closed lid: the arc is gone and the pale dome is much weaker than 150, still faintly visible. Look-down: no arc, a pale patch remains above the lid (look-down does not drive the blink mask). Open eye: the crease is now a short arc over the middle of the lid only, with a paler strip under it; in the squint and look-sideways frames it reads as a drawn hood outline. At full face distance it is still hard to see. Surface detail has not produced a fold that reads at face distance; a real fold in the lid shape is untried.
**Measured (eyegatekw151, David's right eye, limits unchanged):** cornea PASS (60 px highlight, 1 blob). Iris PASS (L 6.2, pupil darker by 6.1). Sclera PASS (unevenness 7.0 vs 9). Tear line PASS (0.72). Lid shadow FAIL 0.94 (min 1; unstable reading, see 149). Lashes: coverage 98% (min 70%) pass; broken-fragment area FAIL 0.35 (whole hairs, about 2 px wide).
**Not run:** shape measurement (geometry unchanged since 149).

### Pass 152 (2026-12-05) Low crease as a fold in the lid shape (new copy /Game/TwinPreset/Kelvin_LidZb, built KelvinLidZb; LidZa kept as fallback)
**Why:** five passes of surface detail did not give a fold that reads at face distance; 3D Modeling: build the fold into the lid shape on a new copy, keep `Kelvin_LidZa` as fallback, watch the disk.
**Changed:** `kelvin_lids.py` gained env `CRF`/`CRD` (how far the fold above the groove comes forward / hangs down, as shares of the groove depth; defaults reproduce fit54z exactly, max diff 0.0). `LIDLINE=1 LUP=1.0 CRF=.8 CRD=.45 ... 15 30 1.5 0.1 fit54zt 1.6 1`: groove 1.6 mm deep (was 0.7), fold above it 1.3 mm forward and 0.7 mm down; 170 head points move, at most 1.0 mm vs fit54z. `dna_fit54zb_neutral.npz` = that plus the raised left eyeball meshes from fit54za. Built with `kw_build.sh zb LidZb 152`; the texture-request step missed the editor once ("no editor found"), so tex/check/build/dress were rerun by hand. Surface maps as pass 151 (same texture crease on top).
**Visual verdict:** not passed; David has not seen it. _kw152.jpg (middle row new, bottom row 151), _bexpr152.jpg, _eyegate152.jpg. Open eye: the crease is a little wider and has real shading under it; up close (eye check sheet) it reads as a clean soft fold line. At full face distance it is still faint, well short of his photo. Closed and look-down lids: a faint ridge and pale band remain. Expressions: no drawn outline; brow nick unchanged. The change from 151 is small.
**Measured (eyegatekw152, David's right eye, limits unchanged):** cornea PASS (61 px). Iris PASS (L 6.2). Sclera PASS (unevenness 7.0 vs 9). Lid shadow PASS 1.16 (min 1; unstable reading, see 149). Tear line PASS (0.89). Lashes NOT MEASURED VALIDLY, reported FAIL: the check's lash on/off switch did not hide the lashes on this new copy (on-off difference 0.16% of pixels), so coverage read 26% (min 70%) and widths 0.2 mm; lashes are visibly present in the render. Cause not traced.
**Not run:** post-build shape measurement on KelvinLidZb.
**Disk:** 110 MB free. The Windows page file grew from 31.4 to 33.5 GB during the build. Deleted superseded Unreal copies `Kelvin_Lid`, `Kelvin_LidW`, built `KelvinLidW` and their hair/brow bindings (passes 139-141; no references); built `KelvinLid` only partly deleted (162 MB left). The built KelvinLidZ / LidZa / LidZb assets exist only in the open editor, not on disk; the character assets `Kelvin_LidZ/Za/Zb` are saved.
**Pass 152 follow-up (same day):** 3D Modeling chose disk option 1. Deleted Unreal's local derived-data cache (4.0 GB); `save_directory` on Built/KelvinLidZa, Built/KelvinLidZb, /Game/TwinPreset, /Game/Twin6Groom returned true and both built folders are on disk (550 MB each). Deleted built `KelvinLidZ` (passes 147-148, superseded by Za; character asset `Kelvin_LidZ` kept) and its bindings. 2.8 GB free. No restart.
**Lash check traced:** the on/off switch itself works (hiding the Eyelashes groom removes every lash, checked by hand). The invalid reading came from the run made with 82 MB free; cause inside that run not pinned down. Rerun (_eyegate152.jpg replaced): lash coverage 99% PASS, widths 0.07 mm PASS, broken pieces 0.27 FAIL; cornea, iris, sclera (7.0), tear line PASS; lid shadow 0.98 FAIL (was 1.16 an hour earlier, unstable as before).
**Correction, lash broken pieces is a real fault, not a view artefact (my earlier "hairs are whole" was wrong):** over the middle of the upper lid Kelvin's lashes curl up into the lid skin, so only short dashes show above the lid edge; the 60% length cut hides most of it. _lash152_len.jpg: full length (left) and 80% (right) show the hairs running up across the lid skin. Same in pass 151, so it predates the fold. Not fixed.

### Pass 153 (2026-12-05) Deeper fold in the lid shape (new copy /Game/TwinPreset/Kelvin_LidZc, built KelvinLidZc; LidZa fallback and LidZb kept)
**Why:** pass 152's fold was still faint at face distance; 3D Modeling: trace the lash check, then the deeper fold.
**Changed:** `LIDLINE=1 LUP=1.0 CRF=.9 CRD=.7 ... fit54zu 2.6 1`: groove 2.6 mm deep (152: 1.6), fold above it 2.3 mm forward and 1.8 mm down; up to 1.4 mm beyond 152. `dna_fit54zc_neutral.npz` = that plus the raised left eyeball meshes. Surface maps as 151/152.
**Build trouble:** kw_build's build step again ran before the editor was ready; tex/check/build redone by hand. The page file grew 1.5 GB (to 35.1 GB) and the cache refilled, so the disk hit 99 MB during the build and all the copy's hair assets (lashes included) were built empty ("DDC request failed"). Cleared autosaves (1.4 GB) and the refilled cache (1.0 GB), saved the copy (549 MB on disk), reloaded its lash and fuzz assets; lashes render again. Its unused stock hair/brow/beard assets are still empty (David's own hair and brows are separate and fine).
**Visual verdict:** not passed, and worse than 152 overall. _kw153.jpg (middle row new, bottom row 152), _bexpr153.jpg, _eyegate153.jpg. Open eye: the fold now shows at face distance, but as a short hard pinched ridge over the middle of the lid, not the long soft fold in his photo. Half blink, full blink, look-down, wide-eyed and brows-down: the ridge stays on the lid as a hard raised line, reading like a scar. The fold is fixed in the resting shape and nothing in this rig flattens it as the lid closes.
**Measured (eyegatekw153, David's right eye, limits unchanged):** cornea PASS (59 px); iris PASS (L 6.3); sclera PASS at the limit (unevenness 9.0 vs max 9; 7.0 in 152); tear line PASS (0.87); lid shadow FAIL 0.47 (min 1); lashes: coverage 90% PASS, broken pieces 0.33 FAIL (real fault, see 152 follow-up).
**Not run:** post-build shape measurement on LidZb or LidZc.
**Conclusion:** depth alone is the wrong lever. 152's depth is about the most a fixed fold can carry without marking the closed lid. A fold that reads open and vanishes closed needs the rig to flatten it with blink and look-down (shape correctives in the rig file), which this build route (Epic's joints-only rig) does not have.
**Disk:** 1.1 GB free; not enough for another build (each build grows the page file about 1.5 to 2 GB).

## Pass 154 (lash trial on Kelvin_LidZb, no build) - not passed
- Crease: pass 152 (Kelvin_LidZb) kept. Failed KelvinLidZc and KelvinDavid builds deleted (source character assets kept). 2.3 GB free.
- Backup: code (scripts, gates, layer code, 5 lid shape archives; 13 MB) pushed to branch `modeling-code`. Not backed up anywhere: Unreal project content 8.0 GB, export 3.6 GB, capture takes 0.6 GB, l5_groom 1.2 GB, l4_skin 0.6 GB, l1_fit 0.5 GB, l3_eyes 92 MB.
- Lash trial: swapped Kelvin's stock lashes for our own short set (David_LashesMH), bound to the LidZb face mesh, with Kelvin's lash material. Level only, no build. img/_lash154_own.jpg, img/_eyegate154.jpg.
- Result: no broken fragments (0.00), hairs point forward and down. But coverage 28% (min 70) and effect 0.0015 (min 0.003): too sparse and too short to read at face distance. FAIL.
- Same run: sclera unevenness 9.16 (max 9) FAIL, lid shadow 0.76 (min 1) FAIL; camera 0.4 cm higher than earlier runs, so not comparable with 152's 7.0.
- Level put back to stock lashes at 60% (pass 152 state).
- Next: regenerate our own set denser and a little longer (groom re-import and re-bind, no MetaHuman build).

## Pass 155 (own lashes regenerated on Kelvin_LidZb, no build) - not passed, David's look decides
- Repo visibility: davidfromkansas/digitaltwin is PUBLIC (anonymous fetch of repo page, notes and a status image all 200). No rebuild set pushed. `modeling-code` branch rewritten to code and settings only (lid shape archives removed).
- Lashes: `scripts/kw_lash.sh 16 0.55 37 26 zt` (defaults LASH_DROOP=60 LASH_CLEAR=0.1 LASH_EVEN=0.6 LASH_LEN=0.85 LASH_END=1.1 LASH_TAPER=3): 1252 upper strands on the fit54zt lid, carried through the groom source head (lash_to_groomhead.py now takes LASH_HEAD), re-imported as /Game/Twin6Groom/David_LashesMH, bound as /Game/TwinPreset/Bind/David_LashesMH_BuiltLidZb, Kelvin's lash material. Kelvin's stock Eyelashes hidden (scripts/_bml.json stock false).
- Why earlier tries failed: without the 60 deg downward turn the strands run under the lid fold and come out through the crease as flecks.
- Measured (eyegatekw155, David's right eye, limits unchanged): cornea PASS (58 px); iris PASS (L 6.5); sclera PASS (unevenness 8.7 vs 9); tear line PASS (0.75); lid shadow FAIL 0.63 (min 1); lashes: coverage 74% PASS (min 70), broken pieces 0.02 PASS, effect 0.0064 PASS, stroke width p90 0.21 mm FAIL by 0.01 (strands overlapping at the outer corner; thinner strands did not change it).
- Visual: even fringe on the lid edge, pointing forward and down, no dashes above the lid, stays on the lid in blink and all six expressions. On the closed lid the fringe reads as a comb and a little long. Lower lashes: none.
- Images: img/_kw155.jpg (bottom row pass 152), img/_bexpr155.jpg, img/_eyegate155.jpg, img/_lash155_close.jpg.

## Pass 156 (shorter lashes + lid shadow, Kelvin_LidZb, no build) - not passed, David's look decides
- Status pushes: text only from here while the repo is public (3D Modeling, 5 Dec). Images for this pass are kept locally in status/img (_kw156.jpg, _bexpr156.jpg, _eyegate156.jpg), not committed.
- Lashes: `LASH_LEN=0.7 LASH_ENDTHIN=0.75 scripts/kw_lash.sh 16 0.55 37 26 zt` (was LEN 0.85, ENDTHIN default 0.5): strands 18% shorter, fewer toward each corner. LASH_LEN 0.62 tried: coverage fell to 69-73%, rejected.
- Lid shadow (`scripts/_bmi.json` "shadow", previous file kept as _bmi_p155.json): ShadowMultiply 0.6 -> 0.7, TopShadowBorder_Radius 0.184 -> 0.30, TopShadow_Radius 0.75 -> 0.80.
- Measured, 3 runs at the final setting (David's right eye, limits unchanged): lashes PASS all 3 (coverage 72-75%, stroke width p90 0.19 mm, broken pieces 0.02-0.03); lid shadow 0.97 / 0.74 / 1.18 (min 1): 1 of 3 passes, mean 0.96, was 0.35-0.63 before; sclera unevenness 9.13 / 9.10 / 9.19 (max 9): FAIL all 3, was 8.7-8.95 at the old shadow. The two pull against each other: a stronger shadow band on the eye white is itself unevenness. Cornea, iris, tear line PASS.
- Visual: closed-lid fringe shorter and less comb-like than 155; open eye unchanged at face distance; lashes stay on the lid in all six expressions. No lower lashes. Shadow change is not visible at face distance.

## Pass 157 (cornea highlight restored, lid-shadow check fixed, lower-lash trial; Kelvin_LidZb, no build) - not passed
- Correction to pass 156: "cornea PASS" was not measured at the final shadow setting. At ShadowMultiply 0.7 the highlight is dimmed below the check (0 px over V 225; still visible as a dimmer dot). Cornea Roughness 0.02 did not bring it back. ShadowMultiply back to 0.6 with the wider radii kept (TopShadowBorder_Radius 0.30, TopShadow_Radius 0.80): cornea PASS, 46-52 px, 5 runs.
- Lid-shadow check (`gates/eye_layer_gates.py`): the swing was NOT the mask (my pass-149 trace was wrong). The layer-on and layer-off renders differ by up to +-0.5 L over the whole frame (skin patch, which the layer does not touch). `eye_white_darkened_by_L` is now the median darkening of the eye white within 1.5 mm below the upper lid line, minus that drift; limit unchanged (min 1). Old whole-white mean kept as `whole_white_mean_L` (evidence only), drift logged as `frame_drift_on_skin_L`.
- New reading, 7 runs: -0.04 to 0.10. Stable, and FAIL: the layer does not darken the eye white under the upper lid at all. Its effect is on the iris and the outer-corner triangle; the old 0.7-1.2 was that corner triangle averaged in plus drift. Not tuned further (3D Modeling: no more shadow passes against the checks).
- Sclera unevenness 9.05-9.14 (max 9) FAIL, comes from the wider radii, not the multiplier. Logged failing, limit unchanged.
- Lower lashes trial (LASH_NL=2 LASH_KL=0.3, 114 strands; lash_to_groomhead.py now leaves lower strands unturned): FAILED visually. Strands root 1-2 mm below the lid edge on the cheek skin and point in mixed directions: reads as stubble. Broken pieces 0.42 (max 0.12). Reverted; scene is upper-only (1103 strands): lashes PASS (coverage 72-73%, p90 0.19 mm, broken 0.02).
- Images local only (repo public): img/_eyegate157.jpg, img/_eyegate157_lower.jpg, img/_kw157_lower.jpg.

## Pass 158 (lower lashes on the lid edge; shadow under the upper lid: 2 tries, no effect; Kelvin_LidZb, no build) - not passed
- Lower lashes, cause of pass 157's stubble: the lower lash cards' root edge sits about 1 mm below the lid margin (median 0.97 mm below and 0.6 mm in front of the tear-line mesh; upper cards 0.16 mm), and the strands followed each card's own fan (sideways spread 0.5). The transfer to the groom head was not the cause (roots stay within 0.5 mm of the stock lash line). Also 3 strands came out NaN in the transfer (degenerate triangle); not fixed, they are dropped by Unreal.
- Fix in `l5_groom/lash_groom.py` (previous file kept as lash_groom_p157.py): lower roots snapped to the lower edge of the tear-line mesh (+0.5 mm forward, 0.4 mm down), pointing forward and 35 deg down with a slight outward lean, about 1.2 mm long shortening to the corners, none on the inner third or the last tenth. `LASH_NL=2 LASH_KL=0.3 LASH_LEN=0.7 LASH_ENDTHIN=0.75 scripts/kw_lash.sh 16 0.55 37 26 zt`: 1105 upper, 94 lower.
- Shadow under the upper lid, try 1: OuterShadow_Radius 0.35 / Hardness 0.5 / Border 0.2 on the lid-shadow layer: no change (band 0.00). Try 2: key light contact shadow length 0.02 -> 0.08: no visible change. Both reverted. Stopped after two tries as instructed.
- Finding: the lid-shadow layer's effect has a hard angular outline (img/_shell158_close.jpg, shadow on-off panel of the check sheet): it only acts inside a polygon over the iris and inner eye white plus the outer-corner triangle, and its edges show up close as a paler angular patch across the iris and eye white. Material settings do not move the outline, so it is the layer's mesh against the eyeball, not a setting. Likely since the lid reshape (pass 146+); not verified on older builds. Needs the layer mesh refitted to the reshaped lids = a build.
- Measured, 3 runs (David's right eye, limits unchanged): cornea PASS 47-50 px; iris, tear line PASS; lid shadow 0.00-0.06 FAIL (min 1); sclera unevenness 9.08-9.19 FAIL (max 9); lashes: coverage 68-71% (min 70): 1 of 3 passes, FAIL; stroke width p90 0.15 mm PASS; broken pieces 0.07-0.08 PASS (max 0.12); lower stroke width 0.09 mm PASS.
- Images local only (repo public): img/_kw158.jpg, img/_bexpr158.jpg, img/_eyegate158.jpg, img/_shell158_close.jpg.

## Pass 159 (upper lash coverage, shape measurement, off-front views, second light; Kelvin_LidZb, no build) - not passed
- Lashes: upper strands per card 16 -> 19 (1302 upper, 102 lower), everything else as pass 158: `LASH_NL=2 LASH_KL=0.3 LASH_LEN=0.7 LASH_ENDTHIN=0.75 . scripts/kw_lash.sh 19 0.55 37 26 zt` (source it; `bash scripts/kw_lash.sh` loses python on PATH). 3 runs: coverage 0.74/0.74/0.72 PASS; stroke p90 0.15-0.19 PASS; broken 0.10-0.11 PASS (max 0.12, closer to the limit than 158's 0.07); lower stroke 0.13 PASS; cornea 48-51 px PASS. Sclera 9.11-9.14 FAIL, lid shadow 0.01-0.05 FAIL (from the run before regeneration, unchanged layers).
- Shape, built KelvinLidZb face (FBX export -> l5_groom/fbx_dump.py -> l3_eyes/preset_shape_err.py):
  - vs its own input (fit54zt): front face p50/p95/max 0.23/0.42/0.61 mm; lids max 0.42 (L) / 0.46 (R) mm. The build reproduces the input.
  - vs David's captured shape (fit54u), re-aligned on the face outside 30 mm of the eyes (the script's own alignment includes the changed lids and smears 1.5 mm onto the forehead; not a real error): beyond 30 mm of each eye centre p95 0.57, max 0.85 mm; 22-30 mm ring p50 1.5, max 5.8 mm; within 22 mm p50 3.7, max 6.7 mm (the Kelvin lids).
- Views (img/_views159.jpg: top row review light, bottom row sun moved to pitch -55 yaw -125; img/_views159z.jpg close crops): 
  - three-quarter and side: a pale hard-edged wedge lies across the iris, and a darker band under the upper lid. It stays with the lid-shadow layer switched off (img/_shell159_tq.jpg, right), so it is not that layer. Cause not traced (cornea/eyeball material or tear-line layer are untested).
  - side: the eye-white shows the same hard-edged bands; lower lid edge reads as a dark line.
  - second light: dark patch under his right eye (the lash on/off panel shows the lashes shading the lower lid and cheek), iris reads black (L 3.7, range 5-12 FAIL), eye-white unevenness 6.9-7.0 PASS, cornea 48-49 px PASS, lid shadow 0.02-0.26 FAIL, lashes FAIL (stroke 0.19-0.21, lower stroke 0.19-0.21, pieces/mm up to 8.3), coverage 0.71.
- Angular shadow outline, older build: check sheets of pass 145 (before the lid reshape), 147 and 158 side by side (img/_shell_hist.jpg): the same hard polygon outline over iris and inner eye-white plus the outer-corner wedge is in all three. It did NOT come from the lid reshape; my pass-158 guess was wrong. It is how Kelvin's shadow layer acts on this face since at least pass 145.
- Images local only.

### Pass 160-161 (no build, `Kelvin_LidZb`; images kept local)
**Scene rebuilt after the editor closed** (spawn, dress, lashes re-imported from the saved Alembic). Anything that re-runs the actor's construction (moving it, `groom_ue_light.py`, a texture import) resets the face to Kelvin's stock skin and eye materials; `scripts/kw_redress.sh` reapplies David's and prints the maps on the face. The first eyeball-only sheet sent was Kelvin's stock eyeball for this reason; corrected.
**Eyeball alone** (`scripts/_iso.py`, hides every face section but the two eyeballs): horizontal line across iris and eye white = sky light with a black lower hemisphere reflected in the eye (gone with `lower_hemisphere_is_black` off); not visible in the assembled face. No pale wedge on the eyeball.
**Pale wedge = the lid shadow layer's mesh (eyeshell section).** Hiding that section (`scripts/_sec.py`) removes it; tear line, lash cards, head and sky light do not. Earlier "stays with the shadow layer off" was wrong (strength 0 still draws a tint). Same mesh explains the angular outline in the shadow panel and the missing shadow under the upper lid. Skin-scattering link dropped as cause. Option without a build: hide the section.
**Lid structure found:** the Kelvin upper lid is hooded: from the rim the skin runs up about 4.5 mm, tucks, and the hood hangs back down to about 0.8 mm below the rim height in front of it. On the outer hood skin the point rows are 1.9 to 2.4 mm apart (not 0.7 to 1.2 as reported; that was the dense tucked layer). The pass-152 groove sat on one row with depth 0.38 to 1.16 mm (peaks at both ends) and at the outer end also pushed points of the tucked layer.
**Corrected fold input shape, not built:** `l3_eyes/crease_rows.py` -> `l3_eyes/dna_fit54zv_neutral.npz` (from the no-crease shape fit54zn0; left eyeball meshes carried from fit54zb). One whole edge loop back 0.9 mm (groove), the loop above it forward 1.0 mm and down 0.6 mm, both scaled by one taper that is full over 0.3 to 0.7 of the lid and zero at both corners; 30 points per eye, max move 1.17 mm. Profile in `l3_eyes/crease_rows_fit54zv.txt`.
**Crease colour band along the same row with the same taper:** `l5_groom/crease_band_rows.py` -> `T_DavidSkinZg`, `T_DavidCM1Zg` (level trial only; scene back on Zf).
**22-30 mm ring:** `l3_eyes/ring_mask.py`. A radius from the eyeball centre cannot separate lids from brow and cheek (32% of ring points are within 12 mm of the lid rim along the skin: corners and hood). Proposed mask: distance along the skin from the rim, full to 12 mm, zero at 20 mm. Ring points beyond 20 mm (21%) return exactly to David's shape; 12 to 20 mm (48%) go from median 0.41 to 0.19 mm; nearer points are lid and keep the change.

### Pass 162 (no build, `Kelvin_LidZb`; images kept local)
**Changed (level only, both reversible):** lid shadow layer mesh hidden at every LOD (`scripts/_sec.py`, `_sec.json` eyeshell; asset and material kept); colour maps `T_DavidSkinZg` + `T_DavidCM1Zg` (tapered crease band along the groove row) in `_bms.json`, pass-159 settings kept as `_bms_p159.json`. `kw_redress.sh` reapplies both.
**Result:** large pale wedge gone front and three-quarter. A smaller pale angular patch remains over the inner lower part of each iris at face distance (fov 12); not in close-ups (fov 3.2 to 4). It goes when the head skin sections are hidden; it stays with the shadow mesh, tear line, lash cards, strand lashes, sun shadows off and with r.SSS.HalfRes 0, Checkerboard 0, Filter 0, Burley.Quality 0. Cause not found. Note: `set_forced_lod` on the face components also resets the materials (redress needed).
