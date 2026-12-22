# The third generation, 21 and 22 December 2026

This file records the third generation of the designs: what was wrong with the second, how the new teeth were made, what was checked and what was left. It is a dated record. It does not describe later builds, and it is not updated when the designs change.

## Why

The owner asked for models as realistic and as anatomically accurate as they could be made, the pulps included. The second generation's plates, sections and meshes were looked at first. Its dimensions were sound, but its forms were not convincing:

- **Occlusal tables** looked modelled in clay: grooves with ragged edges, no clear oblique ridge on the maxillary first molar, a cusp of Carabelli like a drop, and premolar tables without resolved ridges.
- **Crowns and roots** were too simple: a flat paddle for the maxillary central incisor, a rounded square instead of a rhomboid for the maxillary first molar, a step in the dentin at the cervical line, sausage-shaped roots with mitten-like apices.
- **Pulps** had an X-shaped chamber in the maxillary molars, rough canal walls and canals that ended bluntly.
- **The junction** had spikes under some cusps and followed the enamel's grooves too closely.
- **Meshes** had edges shared by four triangles where two sheets of a surface touched.

## How it was made

- **Research first.** Four AI research assistants gathered what a truer form needs: the pulps and roots of the molars, the pulps and roots of the front teeth and premolars, crown and occlusal form, and the enamel–dentin junction with the thickness of enamel over it. The records grew from 1,698 values in 363 sources to 4,029 values in 621 sources. Published pictures were looked at to learn the form; no geometry was copied, traced or fitted.
- **A new kernel.** The shape kernel, the mesher and all sixteen designs were written again; nothing of the second generation's designs was kept except their target dimensions and the forms chosen where teeth vary.
- **Three model teeth, then the rest.** The lead AI session wrote the kernel and designed the maxillary central incisor, the maxillary first molar and the mandibular first molar. Six AI design assistants designed the other thirteen types, in pairs or threes, from the same kernel and one written brief. The lead session looked at pictures, sections and thickness maps of every tooth, returned faults for correction and corrected some itself.
- **Two reviews, then another round.** When all sixteen types were built, two AI reviewers who had taken no part in the designs looked at pictures and sections of every tooth, one at the outer form and one at the pulps, and named what still looked computer-made: roots that shared one taper and one small hook at the tip, canals that stayed plain ellipses whatever the root around them did, molar chambers like boxes with four equal prongs, growth lines that read as print layers in mid-crown, a cusp of Carabelli like a blister, and neighbouring molars with near copies of one table. The lead session checked each point against the pictures; the points that held were corrected.
- **Pictures before numbers.** Every round was judged on pictures first, then on sections, then on measurements. A design was changed for a number only where it missed a well-accepted average.
- **No dental anatomist has reviewed the result**, and the owner had not seen the pictures when the build was made.

## Pulp

- **One continuous space.** Front teeth and premolars with one canal have a single smooth space from the horns to the canal's end: a thin blade beneath the edge or the cusps, widest just below the cervical line and a slim oval canal further down. Three horns in the maxillary central incisor, two in the other incisors, one in the canines.
- **Molar chambers.** Each is a reduced, flatter copy of its crown that widens upwards. The roof sags between slender horns of unequal height that point at the cusp tips; the floor is domed and drawn between the orifices; each canal leaves the floor through a short funnel. The maxillary chambers are flattened mesiodistally, as measured, with the three orifices of the second molar in a flatter triangle than those of the first.
- **Canals take up the form of the root.** The dentin wall is measured all round each canal at every level of the root, and the canal's outline follows what is found: it turns with the root, narrows towards a thin side, bends round a hollow and draws in between two grooves. Its two widths stay as drawn from published sections, and near the foramen it is round.
- **Course.** Each canal follows its root's curve, tapers to a constriction, widens a little and ends under a dimple on the root's surface, a little to the side of the tip. The maxillary first molar's second mesiobuccal canal leaves the chamber separately and joins the first in the apical part of the root.
- **Volumes.** The premolars and all front teeth but the mandibular lateral incisor have larger pulps than in the second generation (the maxillary second premolar's changed most, from 15 to 24 mm³). All molars but the mandibular first and third have smaller ones (the maxillary first molar's 39 instead of 42 mm³). Published volumes disagree several-fold, so the designs follow published widths, heights and wall thicknesses instead.
- **Last corrections.** At the end every canal and root was set beside published widths once more, level by level. The canal of the maxillary second premolar and the distal canal of the mandibular second molar proved too broad faciolingually in the upper half of the root (2.4 mm where walls and sections leave about 1.7; 1.5 to 2 mm where micro-CT gives about 1), and the three roots of the maxillary first molar up to a millimetre too slim near their tips. All three teeth were corrected, and all sixteen were built and checked again.

## Crowns and roots

- **Occlusal tables grow from their cusps.** Every cusp is a mound carried by its own convex ridges, and the developmental grooves are where neighbouring mounds meet. The oblique ridge, the transverse ridge of the mandibular first premolar, the marginal ridges and the fossae between them follow from this, instead of being carved.
- **Outlines.** The maxillary first molar is a rhomboid with the mesiobuccal and distolingual corners drawn out; the maxillary second molar has the distolingual corner cut back; the maxillary third molar is a rounded triangle; the mandibular first molar narrows towards the distal and the lingual.
- **Cusp of Carabelli.** A small cusp with a free tip about two millimetres below the mesiolingual cusp's, set off by an oblique groove from the mesial corner that fades towards the lingual groove, with a lower, softer rise in the dentin beneath it.
- **Walls.** How far each wall bulges beyond the cervical line, at what height, and how the crown and the root leave that line were set beside published profiles for the first time.
- **Front teeth.** The lingual surface is one smooth sheet over the cingulum, the marginal ridges and the fossa; the incisal edge has faint mamelons; the maxillary central incisor has faint labial lobe grooves.
- **Roots.** They keep most of their width through the first quarter, carry the published depressions, among them the long hollow on the mesial root of the mandibular molars, and close to a blunt tip. The bend of a root begins in its apical third, not in its last millimetre, and differs from type to type, as do the side and distance of the foramen. Forks of multi-rooted teeth are rounded.
- **Growth lines** are drawn in the cervical part of the crown only. Real ones are far closer together than the mesh can hold; spread over the whole crown, the wider-set ones looked like steps.

## Enamel and dentin

- **The junction follows from the enamel's thickness.** Under the walls it lies inside the surface by the thickness that published sections give at that height; under the tables it runs beneath the surface at the enamel's own thickness, so ridges come out sharper in dentin and grooves as smooth valleys. Before, the dentin had been a second, separately shaped crown.
- **Horns inside the cusps.** On the first molars the dentin horns were first placed directly beneath the cusp tips. The published distance between the mesial horns of the mandibular first molar is 4.35 mm at the junction against 5.45 mm at the surface, so the horns now stand up to 0.8 mm inside the tips, under thicker outer enamel. The other molars were treated the same way.
- **Front teeth.** Enamel thickness follows published values at set heights, at the contacts, in the fossa and along the edge.
- **No step at the cervical line.** The dentin runs through it smoothly, and the enamel tapers to a thin edge.

## Checks and tooling

- **Meshes.** The surfaces are closed and manifold: every edge is shared by exactly two triangles. The enamel surface, the root surface and the junction are cut along one shared cervical line.
- **New measurements.** Crown profiles and occlusal relief, the latter for the enamel and for the junction. The crown's dentin is now counted above the curved cervical line; it had been cut by a flat plane, which read about a sixth too much on the canines. A cusp's tip is now found by climbing to its own summit; before, a higher ridge nearby could be taken for it.
- **Faults found and fixed on the way.** The wall enamel had ignored the drift of the loft's centre (up to 27% too thick near a fast-moving centre); a hairline where two quadrants of a wall met; a ring in the pulp wall where a canal changes from wider mesiodistally to wider faciolingually, found by two of the design assistants; an off-by-one step from a derivative that was not periodic; glitter along narrow grooves in the pictures.
- **The enamel's edge.** The last fault was seen when the teeth were first drawn with ray tracing in the ToothForm app: a broken white line at the cervical line. Beside that line the enamel had no thickness at all in places, over a strip up to 0.2 mm wide, so that enamel and dentin lay on one another; the second generation had the same fault. The enamel is now designed to gain at least 0.22 mm of thickness for each millimetre above the line, up to 0.45 mm; the least measured on the models is 0.208. All sixteen teeth were built again; of 2,886 measurements, 84 changed, none by more than a quarter of a percent. The verification pass now checks the edge.
- **Older records corrected.** For the maxillary second molar's chamber heights the primary source (Velmurugan 2008) replaced a later paper that quotes it. Two chamber widths from one micro-CT study (Baltacioglu 2018) had been filed under each other's axis. A published set of chamber volumes (BaHattab 2025) contradicts the widths and heights of its own study and now carries that note. The root-wall values of one study of front teeth and premolars (Arılı Öztürk 2024) had been filed at the wrong levels of the root and twice, under two names; they were corrected from the paper's own table. One chapter that nothing quoted any more was dropped.
- **The final build** took about four minutes with `--jobs 3`. It passed every check of the verification pass. Of 1,307 comparisons with a published spread, 61 fall outside it.

## Looked at and left

- **Grooves** are creases without the narrow slits that reach deeper into real enamel, so the enamel under them is thicker than some sections show.
- **Dentin horns** of the premolars and of the molars other than the first follow estimates derived from published section areas; no readable source gave their positions in millimetres except for the lower molars.
- **Central pit of the maxillary first molar.** Its walls open at 82° against a published 58° (SD 13), because the pit is smoothed to what the mesh can hold.
- **Isthmuses, accessory canals and C-shaped canals** are left out: the designs keep the ideal form for study, as the owner asked for the second generation.
