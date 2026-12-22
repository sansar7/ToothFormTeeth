# Methods: how the designed teeth were made and checked

> **Version 3.0.0.** The models, measurements, comparison tables and counts here describe the build of 2026-12-22, the third generation of the designs, and change with every build.

ToothForm Designed Teeth are thirty-two permanent teeth. Sixteen tooth types were each designed once by the generator in [`generator/`](../generator/README.md), as a right tooth with enamel, dentin and pulp, from textbook descriptions and published average dimensions. Each left tooth is the mirror image of its right tooth. They are **idealised forms**: not scans, not specimens, not measured from any real tooth, not reviewed by a dental anatomist and not validated. Where real teeth vary, one common form was chosen, and this document says which.

This record is engineering evidence. It sets each designed dimension beside the published values so that the two can be compared; it is not clinical or expert validation.

## Who made them, and how

- **Three generations.** The first (17 and 18 November 2026) and the second (29 November) were made with one generator; their records are in [`history/`](history/). For the third (21 and 22 December) the shape kernel, the mesher and all sixteen designs were written again. What changed, and why, is in [its record](history/2026-12-22-third-generation.md).
- **An AI assistant wrote the generator and the designs** under the owner's direction. The owner set the goal of each generation; for the third it was teeth as realistic and as accurate as possible, the pulps included. The lead assistant wrote the kernel and three model teeth (the maxillary central incisor #8, the maxillary first molar #3 and the mandibular first molar #30). AI design assistants then designed the other thirteen types with the same kernel and one written brief, and the lead assistant looked at the pictures and sections of every tooth, had faults corrected and corrected some itself. The owner had not reviewed the pictures of the third generation when it was built.
- **AI research assistants read the literature** (below). Their findings are kept, with citations, in [`generator/research/`](../generator/research/) and [`generator/references.py`](../generator/references.py).
- **What was looked at.** Published photographs, micro-CT pictures and online viewers of teeth were looked at as a visual yardstick, and for the first three types of the first generation three scans of an earlier version of the ToothForm app. **No scan geometry was copied, traced or fitted**, and nothing in the generator reads a scan. For the pulps and roots of the front teeth and premolars, a research assistant also measured widths on published micro-CT pictures and scaled them to the tooth. Those are its own readings, not values their authors reported, so they guided the designs but are not among the recorded values.
- **What the designs keep.** The outer dimensions of the second generation, which lie between the two standard tables, and the forms it chose where teeth vary; the mandibular first molar as the measure of occlusal relief; and the owner's rule that the anatomy stays ideal for study, with adjacent canals separate.

## The sixteen tooth types

<!-- generated:tooth-types -->
| Type (right / left Universal number; FDI) | Built in | Form designed |
|---|---|---|
| Maxillary central incisor (#8 / #9; 11 / 21) | `design_max_central.py` | Broad crown with faint labial lobe grooves, a smooth lingual fossa above the cingulum; a pulp wide from side to side with three horns, one canal |
| Maxillary lateral incisor (#7 / #10; 12 / 22) | `design_max_lateral.py` | Rounder incisal angles, deeper lingual fossa with a small pit, slender root whose apex curves distally; two pulp horns, one canal |
| Maxillary canine (#6 / #11; 13 / 23) | `design_max_canine.py` | One cusp with a labial ridge, a lingual ridge between two fossae, the longest root; a pulp widest just below the cervical line, one canal |
| Maxillary first premolar (#5 / #12; 14 / 24) | `design_max_pm1.py` | Two cusps, a central groove that runs over the mesial marginal ridge, a mesial hollow from the crown onto the root, two roots dividing in the middle third, two canals |
| Maxillary second premolar (#4 / #13; 15 / 25) | `design_max_pm2.py` | Two nearly equal cusps, a short central groove with fine grooves running into it, one root with one oval canal |
| Maxillary first molar (#3 / #14; 16 / 26) | `design_max_m1.py` | Rhomboid crown, four cusps and a cusp of Carabelli, oblique ridge, three spread roots, four canals (the second mesiobuccal canal joins the first) |
| Maxillary second molar (#2 / #15; 17 / 27) | `design_max_m2.py` | Smaller distolingual cusp, no Carabelli cusp, a weaker oblique ridge, roots closer together and inclined distally, three canals |
| Maxillary third molar (#1 / #16; 18 / 28) | `design_max_m3.py` | Smallest crown, a rounded triangle with a low distolingual cusp and fine wrinkles, roots fused into one grooved, tapering body, three canals |
| Mandibular central incisor (#25 / #24; 41 / 31) | `design_man_central.py` | Narrow symmetrical crown with a nearly smooth lingual surface, root flattened mesiodistally, a ribbon-shaped pulp and canal |
| Mandibular lateral incisor (#26 / #23; 42 / 32) | `design_man_lateral.py` | Slightly larger, distoincisal angle rounder, crown turned a little on its root |
| Mandibular canine (#27 / #22; 43 / 33) | `design_man_canine.py` | Longer, narrower crown, straight mesial outline, cusp tip a little lingual of the root axis, faint cingulum, grooved root |
| Mandibular first premolar (#28 / #21; 44 / 34) | `design_man_pm1.py` | Tall buccal cusp, small lingual cusp, a transverse ridge between two fossae, crown tilted lingually, mesiolingual groove, one canal |
| Mandibular second premolar (#29 / #20; 45 / 35) | `design_man_pm2.py` | Three cusps with a Y-shaped groove pattern, one canal |
| Mandibular first molar (#30 / #19; 46 / 36) | `design_man_m1.py` | Five cusps, two buccal grooves and a lingual groove, two roots, the mesial one curved distally, three canals |
| Mandibular second molar (#31 / #18; 47 / 37) | `design_man_m2.py` | Four cusps with a cross-shaped groove pattern, roots closer, more parallel and inclined distally, three canals |
| Mandibular third molar (#32 / #17; 48 / 38) | `design_man_m3.py` | Rounded four-cusp crown with a wrinkled table, roots fused and curved distally, two canals |
<!-- /generated:tooth-types -->

## Forms chosen where teeth vary

Real teeth vary; each type here shows one common form. The prevalences behind each choice are recorded with the tooth (the section "Recorded values with nothing measured against them" of its comparison table in `literature/comparison/`).

<!-- generated:forms-chosen -->
| Tooth | Form designed | Why |
|---|---|---|
| Maxillary first premolar | Two roots (buccal and palatal) dividing in the middle third, two canals | The commonest form in most samples (53–66% two-rooted outside East Asian samples) and the textbook form |
| Maxillary second premolar | One root, one oval canal | One canal in 55–60% |
| Mandibular first premolar | One lingual cusp, one canal | Textbook form; one canal in 63–94% |
| Mandibular second premolar | Three cusps (Y groove pattern), one canal | Three-cusp type in 37–54%; one canal in about 98% |
| Maxillary first molar | Cusp of Carabelli present; four canals, the second mesiobuccal canal joining the first | Carabelli trait in 47–71%; second mesiobuccal canal in about 70–76% |
| Maxillary second molar | Four cusps, three separate roots, three canals | Second mesiobuccal canal in the minority (23–39% in most samples) |
| Mandibular second molar | Four cusps with a cross-shaped groove pattern, two separate roots, three canals | Four cusps in 72–94%; C-shaped canals are the minority outside East Asian samples |
| Third molars (all four) | Crown like a smaller second molar with four cusps; roots fused into one tapering body, three canals (upper) or two (lower) | Textbook description. Third molars vary more than any other tooth: fused roots were found in 31–37% of the samples read, and five cusps are about as common as four on the lower third molar in some samples |
<!-- /generated:forms-chosen -->

Third molars are the least certain forms here.

## Method in brief

- **Outer form.** Each tooth is a set of smooth outlines (mesial, distal, facial and lingual, against height) with a rounded cross-section between them, plus anatomy drawn on the walls: labial hollows, developmental grooves, the cusp of Carabelli, root depressions. Multi-rooted teeth have a trunk that divides into separate root lofts joined by a rounded fork, so each furcation entrance sits near its recorded distance from the cervical line. The roots keep most of their width through the first quarter and close to a blunt tip.
- **Occlusal tables.** Every cusp is a mound carried by its own ridges: the triangular ridge, the mesial and distal arms of the crest line and accessory ridges, each convex across and steepest near its foot. Neighbouring mounds meet in narrow creases, which are the developmental grooves; between the ridges of one cusp run shallower supplemental grooves that fade as they climb. The groove is shallower where a ridge crosses it (the oblique, transverse and marginal ridges) and deepest at the pits.
- **Front teeth.** The lingual surface is one smooth sheet through the cingulum, the marginal ridges and the fossa; the incisal edge has faint mamelons.
- **Enamel–dentin junction.** The junction is not a second, separate shape: it is drawn from the outer surface and the thickness of the enamel at each place.
  - *Under the walls* the thickness is nothing at the cervical line and grows towards the cusps or the edge along the curve that published sections give, by share of the way from the cervical line to the dentin's own rim. On the front teeth it follows published thicknesses at set heights above the cervical line, at the contacts, along the edge and in the fossa, as far as they exist.
  - *Under an occlusal table* the junction runs beneath the surface at the enamel's own thickness, as micro-CT studies show it nearly does. That thickness differs between the tip of a cusp and its inclines, from cusp to cusp, under the grooves and on the marginal ridges. The ridges therefore come out lower and sharper in the dentin than in the enamel, and the grooves as smooth valleys.
  - *The dentin horns of the molars* stand a little inside the enamel's cusp tips (0.1 to 0.8 mm, seen from above) and end in a point, as they do in measured lower molars. The one exception is the low distolingual cusp of the maxillary third molar, under which the dentin forms a ridge without a horn of its own.
  - *The labial dentin of the maxillary central incisor* carries five low upright ridges.
  - The dentin runs through the cervical line without a step, and the enamel tapers to a thin edge there: at least 0.22 mm of thickness for each millimetre above the line, up to 0.45 mm.
- **Pulp.** Designed separately and kept a set distance inside the dentin. A chamber is a reduced, flatter copy of the crown: its roof sags between horns that point at the cusp tips, and its floor is drawn between the canal orifices. Front teeth and premolars have one continuous space from the horns to the end of the canal, a thin blade under the edge that is widest just below the cervical line and a slim oval canal further down. Its outline also takes up the form of the root around it, as measured on the drawn root at each level: it turns with the root, narrows towards a thin side, bends round a hollow and draws in between two grooves, while its two widths stay as drawn. Each canal tapers to a constriction, widens a little and ends just under a dimple on the root's surface, the apical foramen, a little to the side of the tip. The canals are kept separate, as the ideal form for study: canals that share a root are not joined by an isthmus. The one exception is the chosen form of the maxillary first molar, whose second mesiobuccal canal runs into the first.
- **Dimensions.** Where the two standard tables differ (Wheeler's carving dimensions and Woelfel's measured averages), the design sits between them. The rule followed: slight variation between studies is acceptable; a design changes only where it misses a well-accepted average.
- **Natural irregularity and texture.** The outer surface carries a very slight seeded undulation, the grooves wander by about a tenth of a millimetre, the cervical line by about 0.02 mm, and the walls' enamel carries growth lines (perikymata) at the depth of the measured medians, drawn two to six times further apart than real ones so that the detail mesh can hold them, and only in the cervical part of the crown; the display level leaves them out. The junction and the pulp wall are smooth. The seeds are fixed, so a rebuild from the same sources on the same platform gives the same teeth.
- **Meshes.** Each field is sampled on a grid (0.05 mm for the detail level, 0.10 mm for the display level) and turned into a closed manifold surface (dual marching cubes), whose vertices are then spread evenly and moved onto the exact field. The enamel surface, the root surface and the junction are cut along the cervical line and joined to one shared line of vertices, so enamel and dentin share that line exactly. The left tooth of each type is the right tooth mirrored across the plane x = 0, with the triangle winding reversed. [`DATA.md`](DATA.md) describes the files.
- **Pictures.** The long sections on the plates are curved cuts that follow the canals: a flat cut leaves a curved canal part of the way down and makes it look shorter than it is. The level sections are flat.

<!-- generated:results -->
## Designed against recorded dimensions

Built and measured 2026-12-22. Each tooth type's full table (designed value, recorded value, published spread, source, verdict) is in `literature/comparison/<type>.md`; every row is also in `literature/comparison/comparison_all.csv`.

| Tooth type | Comparisons | Inside the published spread | Outside it | No spread: match | No spread: differ |
|---|---|---|---|---|---|
| Maxillary central incisor | 143 | 90 | 6 | 33 | 14 |
| Maxillary lateral incisor | 98 | 64 | 2 | 19 | 13 |
| Maxillary canine | 125 | 86 | 1 | 26 | 12 |
| Maxillary first premolar | 89 | 72 | 2 | 11 | 4 |
| Maxillary second premolar | 82 | 63 | 2 | 12 | 5 |
| Maxillary first molar | 189 | 121 | 17 | 38 | 13 |
| Maxillary second molar | 92 | 68 | 6 | 6 | 12 |
| Maxillary third molar | 45 | 30 | 0 | 7 | 8 |
| Mandibular central incisor | 90 | 61 | 3 | 18 | 8 |
| Mandibular lateral incisor | 81 | 52 | 4 | 16 | 9 |
| Mandibular canine | 122 | 98 | 5 | 11 | 8 |
| Mandibular first premolar | 80 | 64 | 1 | 10 | 5 |
| Mandibular second premolar | 80 | 63 | 1 | 12 | 4 |
| Mandibular first molar | 235 | 167 | 8 | 42 | 18 |
| Mandibular second molar | 131 | 103 | 1 | 14 | 13 |
| Mandibular third molar | 60 | 44 | 2 | 6 | 8 |
| **All 16 types** | **1742** | **1246** | **61** | **281** | **154** |

"Inside" means within two standard deviations, one interquartile range or the published range of that source. "Match" means within 0.15 mm or 5% (whichever is larger) of a value published without a spread.

### Rows outside a published spread

| Tooth type | Structure | Designed | Recorded | Published spread | Source |
|---|---|---|---|---|---|
| Maxillary central incisor | Incisal ridge thickness, 1 mm below the edge | 2.04 | 1.75 | 1.5-2 | Woelfel |
| Maxillary central incisor | Labial enamel 1 mm above the cervical line | 0.33 | 0.60 | IQR 0.2 | AlZahawi2023 |
| Maxillary central incisor | Pulp volume (mm³) | 16.06 | 5.61 | SD 2.04 | BaHattab2025 |
| Maxillary central incisor | Root surface area (mm²) | 218.42 | 152.44 | SD 29.27 | Martin2008 |
| Maxillary central incisor | Cervix, faciolingual | 6.15 | 7.59 | SD 0.60 | Santos2022 |
| Maxillary central incisor | Lingual fossa depth | 0.50 | 1.52 | SD 0.21 | Ozaki1986 |
| Maxillary lateral incisor | Crown, mesiodistal | 6.73 | 7.20 | 7.07-7.38 | Magne2003_ante |
| Maxillary lateral incisor | Root surface area (mm²) | 179.56 | 130.33 | SD 24.18 | Martin2008 |
| Maxillary canine | Crown dentin and pulp volume (mm³) | 149.07 | 106.18 | SD 20.06 | BlascoMoreno2024 |
| Maxillary first premolar | Buccal cusp to furcation | 15.23 | 11.55 | SD 1.12 | Deutsch2005 |
| Maxillary first premolar | Lingual cusp, slope of its inner side (degrees) | 32.40 | 40.00 | SD 1.9 | Xie2017 |
| Maxillary second premolar | Buccal cusp, slope of its inner side (degrees) | 42.70 | 49.00 | SD 1.6 | Xie2017 |
| Maxillary second premolar | Lingual cusp, slope of its inner side (degrees) | 32.58 | 40.00 | SD 1.9 | Xie2017 |
| Maxillary first molar | Enamel over the occlusal basin, mean | 1.25 | 1.36 | SD 0.012 | Kono2004_maxi |
| Maxillary first molar | Enamel at the mesiobuccal cusp tip | 0.83 | 1.17 | IQR 0.22 | Zhang2026 |
| Maxillary first molar | Enamel at the mesiolingual cusp tip | 1.52 | 1.93 | IQR 0.13 | Zhang2026 |
| Maxillary first molar | Enamel at the distolingual cusp tip | 1.41 | 1.84 | IQR 0.30 | Zhang2026 |
| Maxillary first molar | Pulp chamber volume (mm³) | 26.91 | 7.75 | SD 2.88 | BaHattab2025_maxi |
| Maxillary first molar | Pulp volume (mm³) | 39.36 | 33.35 | SD 2.95 | Baltacioglu2018 |
| Maxillary first molar | Canal orifices, distobuccal to palatal | 4.43 | 5.14 | 5.06-5.22 | Vhorkate2022 |
| Maxillary first molar | Pulp floor to furcation | 2.75 | 2.47 | SD 0.11 | Gaba2019 |
| Maxillary first molar | Pulp chamber height | 1.78 | 3.19 | SD 0.54 | Khojastepour2008 |
| Maxillary first molar | Canal orifices, mesiobuccal to distobuccal | 2.88 | 2.33 | SD 0.22 | Reda2023 |
| Maxillary first molar | Canal orifices, distobuccal to palatal | 4.43 | 2.96 | SD 0.44 | Reda2023 |
| Maxillary first molar | Central pit, opening angle (degrees) | 81.87 | 56.40 | SD 12.2 | Iwakura1983 |
| Maxillary first molar | Crown beyond the cervical line, mesial | 1.01 | 1.15 | 1.1-1.2 | Kubota1994 |
| Maxillary first molar | Mesial contact, above the cervical line | 4.25 | 3.75 | 3.6-3.9 | Kubota1994 |
| Maxillary first molar | Crown beyond the cervical line, distal | 1.17 | 1.23 | 1.2-1.25 | Kubota1994 |
| Maxillary first molar | Distal contact, above the cervical line | 4.27 | 3.95 | 3.7-4.2 | Kubota1994 |
| Maxillary first molar | Facial height of contour, above the cervical line | 2.12 | 1.70 | 1.5-1.9 | Kubota1994 |
| Maxillary second molar | Enamel over the occlusal basin, mean | 1.29 | 1.44 | SD 0.021 | Kono2004_maxi |
| Maxillary second molar | Canal orifices, distobuccal to palatal | 3.90 | 5.35 | 4.9-5.8 | Vhorkate2022 |
| Maxillary second molar | Canal orifices, distobuccal to palatal | 3.90 | 3.25 | SD 0.2 | Reda2023 |
| Maxillary second molar | Crown beyond the cervical line, mesial | 0.77 | 0.90 | 0.8-1.0 | Kubota1994 |
| Maxillary second molar | Lingual height of contour, above the cervical line | 2.47 | 2.20 | 2.0-2.4 | Kubota1994 |
| Maxillary second molar | Crown beyond the cervical line, distal | 1.16 | 1.25 | 1.2-1.3 | Kubota1994 |
| Mandibular central incisor | Pulp volume (mm³) | 7.28 | 27.31 | SD 7.68 | Lima2020 |
| Mandibular central incisor | Pulp surface area (mm²) | 44.01 | 82.81 | SD 15.04 | Lima2020 |
| Mandibular central incisor | Root surface area (mm²) | 161.97 | 109.78 | SD 20.0 | Martin2008 |
| Mandibular lateral incisor | Pulp volume (mm³) | 8.62 | 35.88 | SD 11.11 | Lima2020 |
| Mandibular lateral incisor | Pulp surface area (mm²) | 50.21 | 97.64 | SD 18.83 | Lima2020 |
| Mandibular lateral incisor | Proximal enamel at the distal contact | 0.78 | 0.56 | SD 0.08 | Konstantinidou2023 |
| Mandibular lateral incisor | Proximal enamel at the mesial contact | 0.66 | 0.99 | SD 0.16 | GonzalezGarcia2025 |
| Mandibular canine | Proximal enamel at the mesial contact | 1.11 | 0.90 | SD 0.08 | Iplinsky2024 |
| Mandibular canine | Pulp volume (mm³) | 17.77 | 50.00 | SD 11 | Kazmi2019 |
| Mandibular canine | Pulp volume (mm³) | 17.77 | 58.00 | SD 14 | Kazmi2019 |
| Mandibular canine | Proximal enamel at the mesial contact | 1.11 | 0.78 | SD 0.106 | VelliniFerreira2012 |
| Mandibular canine | Mesial contact, above the cervical line | 5.31 | 4.05 | SD 0.50 | Hisamitsu1974 |
| Mandibular first premolar | Dentin wall, facial, at the cervical line | 2.13 | 2.68 | SD 0.2 | AriliOzturk2024 |
| Mandibular second premolar | Overall length | 22.75 | 20.00 | SD 1.3 | Kulkarni2020 |
| Mandibular first molar | Pulp chamber volume (mm³) | 25.69 | 7.77 | SD 2.76 | BaHattab2025 |
| Mandibular first molar | Mesiobuccal to mesiolingual orifice | 2.59 | 3.62 | SD 0.51 | WangD2025 |
| Mandibular first molar | Dentin towards the furcation, mesiobuccal canal, 2 mm below the furcation | 1.14 | 0.83 | SD 0.15 | Zhou2020 |
| Mandibular first molar | Central fossa below the plane of three cusp tips | 2.85 | 2.33 | SD 0.21 | Ozaki1984 |
| Mandibular first molar | Central fossa below the plane of three cusp tips | 2.85 | 2.33 | SD 0.18 | Kanazawa1987 |
| Mandibular first molar | Cusp tips, mesiobuccal to distal | 6.91 | 7.44 | SD 0.18 | Kanazawa1987 |
| Mandibular first molar | Cusp tips, distobuccal to distolingual, at the enamel–dentin junction | 5.01 | 5.96 | SD 0.40 | Kanazawa1987 |
| Mandibular first molar | Enamel at the distobuccal cusp tip | 1.64 | 1.91 | IQR 0.26 | Zhang2026 |
| Mandibular second molar | Enamel over the occlusal basin, mean | 1.33 | 1.46 | SD 0.017 | Kono2004_mand |
| Mandibular third molar | Cusp tips, distobuccal to distolingual | 4.93 | 6.39 | SD 0.54 | Kanazawa1987 |
| Mandibular third molar | Cusp tips, distobuccal to distolingual, at the enamel–dentin junction | 4.60 | 5.40 | SD 0.39 | Kanazawa1987 |
<!-- /generated:results -->

## How the comparison was made

- **Literature.** Two searches on 17 November 2026 collected the recorded values for the first three teeth. On 18 November five more covered the other thirteen teeth, tables that span all teeth (root surface areas, proximal enamel, volumes) and material properties; a sixth, in the verification pass, read Wheeler's chapter tables for nine teeth directly. On 21 and 22 December four more searches gathered what a truer form needs: the pulps and roots of the molars, the pulps and roots of the front teeth and premolars, crown and occlusal form, and the enamel–dentin junction with the thickness of enamel over it. Each entry records what was measured, how, on whom, and whether the source was read or only quoted.
- **Cleaned for publication.** For this dataset the records were cleaned without changing any value that remains: each source is cited as published; links to sites that republish textbook chapters, figures or tables, and to image hosts, were removed and replaced by a note of how the source was read; entries whose only source was unpublished course or lecture notes, or values seen only in search-result snippets of a study guide or student notes, were dropped; numbers were taken out of the form facts drawn from textbooks; and a value from a textbook is kept only where it is set against a design, as a row of a comparison or as a limit of the verification's dimension check. A source that nothing uses any more is removed; a test fails if one is left. What the clean-up of 18 November dropped is counted in [the record of that build](history/2026-11-18-build.md); the corrections of 21 December to older records are in [the record of this generation](history/2026-12-22-third-generation.md).
- **Repeated values.** Some studies were recorded by more than one search, under two keys, or twice under one key. A row repeats an earlier one when both have the same tooth type, measurement and value and come from the same published work: the same DOI or PubMed link or, where there is no link, the same citation. In this build <!-- generated:repeated-rows -->64 comparison rows repeat a value that the same published work already supplies for the same structure (58 under another source key, 6 under the same key)<!-- /generated:repeated-rows -->. The tables keep every row as recorded; counting each repeated value once gives <!-- generated:comparison-counts-once -->1,678 comparisons, 1,189 of the 1,250 with a published spread inside it<!-- /generated:comparison-counts-once -->.
- **Measurement.** `measure.py` measures the built tooth, not the design numbers: crown and root dimensions, the cervical line, cusp tips and the distances between them, enamel thickness at set places, tissue volumes and areas, the pulp chamber, horns, orifices, canal diameters near the apex, furcation levels, root trunks and root divergence. New in this generation are the crown's profile on each side (how far it bulges beyond the cervical line and how high, how the crown and the root leave that line, how the walls lean) and the relief of the occlusal table (the heights of cusps, notches and marginal ridges above the central fossa with the plane of three cusps level), the latter for the enamel surface and for the junction.
- **Like with like.** Studies differ in population, age and method (callipers on extracted teeth, radiographs, CBCT, micro-CT) and in where they measure from. Where a study measured from the central fossa or from the midpoint between the cusp tips, the model is measured the same way. A designed value can sit inside one study's spread and outside another's; both rows are shown.
- **Verdicts.** Each row's verdict names what was tested (for example "within 2 SD" or "within 0.15 mm or 5%"); [`DATA.md`](DATA.md#literature) defines each one and says which count as inside, outside, match and differ.

## Verification pass

After all sixteen types are built, a further pass checks that they have the outcomes wanted. `verify_designed.py` reads the model files themselves for the connectivity, thickness, mirror and relief checks; the dimension, form and canal checks use the measurements that `measure.py` took from the built teeth and recorded in each design record. Its limits are working rules of the script, not published standards. The result is in `literature/comparison/verification.json`, which names the checks: <!-- generated:verification-checks -->`dimensions`, `form`, `meshes`, `enamel`, `dentin`, `canals`, `mirror`, `materials`, `occlusal`<!-- /generated:verification-checks -->.

| Check | Outcome wanted | How it is checked |
|---|---|---|
| `meshes` | Enamel, dentin and pulp in every tooth, fitting exactly | Each tissue mesh closed, every edge shared by exactly two triangles; each of the four interfaces one connected piece, at both levels of detail |
| `dimensions` | Textbook dimensions, full-length roots | Crown and root lengths, crown and cervical diameters and cervical-line curvature between Wheeler's table and Woelfel's averages (0.2 mm tolerance, 0.35 mm for the curvature) |
| `form` | Textbook form | Mesial and distal contact areas and the facial and lingual crests of curvature in the thirds of the crown where the recorded form facts place them |
| `enamel` | No thin spot in the enamel | Thinnest enamel in the occlusal or incisal half at least 0.30 mm; beside the cervical line, where it tapers to a thin edge, at least a tenth of the distance from that line |
| `dentin` | Sound dentin around the pulp | The pulp at least 0.8 mm from the enamel–dentin junction and, more than 1 mm from an apical foramen, at least 0.25 mm from the root surface |
| `canals` | Chamber flowing into tapered canals | Each canal ends 0.3–1.5 mm short of its apex, at its foramen; its diameters 1–5 mm from the apex do not narrow towards the crown by more than 0.10 mm. For the third molars, whose roots are fused, the distance is taken to the one apex of the root body |
| `mirror` | Both sides | The left tooth read back and compared with the right tooth mirrored; the mesial axis recorded |
| `materials` | Material and optical data attached | The material block present in each model file |
| `occlusal` | Occlusal anatomy at the level of #30 | Fine relief of each premolar and molar occlusal table (the surface seen from above minus the same map smoothed over about a millimetre) between 0.75 and 1.6 times the mandibular first molar's |
| (with `--relief`) | Very slight irregularity | Each type built at 0.1 mm with and without its seeded irregularity; the difference measured on each layer (rms, and largest). Recorded, not passed or failed. The growth lines, which that grid leaves out, and the unevenness of the cervical line are not counted |
| `checksums` | The files are the ones listed | Only when the pass is run on the repository (`--dataset`): every model file present matches `SHA256SUMS` |

Result for the build described here: <!-- generated:verification-result -->16 tooth types, 9 checks each: all pass<!-- /generated:verification-result -->. Thinnest tissues: <!-- generated:verification-thickness -->Enamel 0.37–0.73 mm; pulp to root surface 0.40–0.72 mm; junction to pulp 0.86–1.67 mm<!-- /generated:verification-thickness -->. Largest narrowing of a canal towards the crown: <!-- generated:verification-canals -->0.00 mm<!-- /generated:verification-canals -->. Occlusal fine relief: <!-- generated:verification-occlusal -->Premolars and molars 0.160–0.243 mm rms, 0.94–1.43 times the mandibular first molar's 0.170 mm<!-- /generated:verification-occlusal -->. Seeded irregularity, rms and largest: <!-- generated:verification-relief -->Root surface 0.004–0.008 mm (largest 0.01–0.03); crown walls 0.005–0.010 (0.01–0.05); occlusal tables 0.038–0.075 (0.11–0.72; #30 0.057 and 0.32); incisal parts of the anterior teeth 0.002–0.004 (0.01); junction 0.000–0.051 (0.00–0.28)<!-- /generated:verification-relief -->.

What earlier passes found and fixed is in the records of [18 November](history/2026-11-18-build.md) and [29 November](history/2026-11-29-second-generation.md); what was looked at in this generation is in [its record](history/2026-12-22-third-generation.md).

This pass is engineering evidence. It does not replace a review by a dental anatomist.

## Known differences from the recorded values

The rows of the current build that fall outside a published spread are listed in the results table above. The main kinds of difference are these:

- **Pulp volumes and areas sit inside a wide published scatter.** Studies of the same tooth disagree several-fold: 11 to 58 mm³ for the mandibular canine, 6 to 16 mm³ for the maxillary central incisor. One CBCT study gives the first molars chambers of 8 mm³, which cannot hold the chamber widths and heights that it and others measured in the same teeth; two studies give the mandibular front teeth pulps of 27 to 58 mm³, more than their recorded canal diameters allow. The designed pulps follow the linear measurements (chamber widths and heights, the levels of the horns and of the floor, canal widths and dentin walls at several levels). Their volumes fall between the studies; the maxillary central incisor's (16 mm³) is at the top of them, and the maxillary first molar's (39 mm³) is above the 33 mm³ (SD 3) of one micro-CT study.
- **Root surface area.** The incisors agree with the membrane measurements and, in the upper jaw, with one or two CBCT studies. They lie well above another CBCT study, which had slices of 0.28 mm.
- **Distances between canal orifices.** Two CBCT studies give the distobuccal to palatal distance as 5.1 and 3.0 mm in the maxillary first molar and as 5.4 and 3.3 mm in the second. The designs lie between them, as two further studies do, and so outside both. The mesiobuccal and distobuccal orifices of the first molar are 2.9 mm apart, as in one study (2.8 mm) and further than in another (2.3 mm). Published distances between the two mesial orifices of the mandibular first molar run from 1.9 to 3.8 mm, partly because they were read at different levels; the design has 2.6 mm.
- **Chamber of the maxillary first molar.** Its height (1.8 mm) is less than one study read on bitewings of young adults (3.2 mm), and agrees with extracted teeth (1.9 mm) and with a CBCT study (2.1 mm). Its floor lies 2.7 mm above the furcation, against 2.5 mm (SD 0.1) in one study and 2.0 to 3.1 mm in four others.
- **Side contours of the maxillary molars.** One study of Japanese teeth prints only the range of its group means, a tenth to a few tenths of a millimetre wide. The designs follow the textbook contact and crest levels, which differ from it by up to 0.5 mm.
- **Inner slopes of the maxillary premolars' cusps** are 6 to 8 degrees flatter than in a study that pooled first and second premolars; cusp heights and the distances between the tips agree with the other sources.
- **Central pit and fossa of the first molars.** The walls of the maxillary first molar's central pit open at 82°, against 56 to 58° (SD 12 to 13) in children's unworn teeth: the pit is as narrow as the mesh can hold smoothly. The mandibular first molar's central fossa lies 2.8 mm below the plane of three cusp tips, close to a Dutch sample (2.7 mm) and deeper than two Japanese ones (2.3 mm).
- **Enamel over the cusp tips.** A CBCT study of children's unworn first molars has 0.3 to 0.4 mm more at four of the nine tips; the designs follow micro-CT sections there.
- **Proximal enamel of the mandibular lateral incisor and canine.** Published values run from 0.6 to 1.0 mm at the lateral incisor's contacts and from 0.8 to 1.3 mm at the canine's mesial contact. The designs lie between them.
- **Distal cusps of the mandibular first and third molars** stand closer together than in one sample of Japanese molars, all of them with five cusps. The designed third molar has four and tapers distally, the commoner textbook form.
- **Values with a very narrow published spread.** The mean enamel over the occlusal basin of three molars is given with standard deviations of 0.012 to 0.021 mm. The designs are 0.11 to 0.14 mm thinner, a small difference that still falls outside such a spread.
- **Rows measured in another way,** all of the maxillary central incisor. One study measured the lingual fossa from a plane through the marginal ridges and the top of the cingulum; here, as in two studies of casts, it is measured from the ridges beside it. The labial enamel 1 mm from the cervical line comes from CBCT, whose voxels are about as large as the enamel there is thick; the design follows sections. The cervix is 7.3 to 7.6 mm deep faciolingually on a CBCT study's slices, against 6.0 and 6.4 mm in the two standard tables, which the design follows.
- **Rows where the design follows the textbook or the other measurements of the same tooth:** the width of the maxillary lateral incisor on photographs, the maxillary central incisor's incisal thickness, the dentin of the maxillary canine's crown in women, the height of the mandibular canine's mesial contact, the facial dentin wall of the mandibular first premolar at the cervical line, the length of the mandibular second premolar in women, the depth of the maxillary first premolar's furcation, and the dentin between the mandibular first molar's mesiobuccal canal and the furcation, which is thicker (1.1 mm) than in one CBCT study (0.8 mm) and agrees with another.
- **Not compared with anything:** measurements for which no readable source gave a number. They follow textbook description and the neighbouring teeth, and are listed in `measurements_all.csv` only.

## Limits

- **Not validated.** The forms follow textbook descriptions and publications as read by AI assistants. No dental anatomist has checked the outlines, the occlusal anatomy, the junction or the pulp.
- **One ideal each.** These are single idealised teeth, not statistical means of a measured population, and one common form was chosen wherever teeth vary.
- **Left teeth are mirrors.** A real dentition is not perfectly symmetrical.
- **Ideal forms for study.** Where real teeth commonly show an irregularity (an isthmus between two canals of one root, a C-shaped canal in fused roots, an accessory canal), the designs keep the clean form.
- **Young adult pulps.** The pulps are those of a young adult: published pulps come from teeth of mixed age, in which secondary dentin has lowered the horns and narrowed the canals.
- **Simplified structures.** There is no separate cementum layer (the root surface is the dentin surface; cementum thickness is recorded in the material data), no accessory or lateral canals and no apical delta. Each canal ends about a tenth of a millimetre under a dimple that marks its foramen, so the pulp's surface stays closed and does not open to the outside. Canals that share a root are separate canals without an isthmus, a fin or any other connection (the one exception is the maxillary first molar's second mesiobuccal canal, which runs into the first), although such connections are common in real teeth; the canals of the third molars' fused roots are separate too. The fissures are creases, without the narrow slits that reach deeper into real enamel.
- **Sources.** Not every source was read in full: some values come from abstracts, some from textbook tables (several as reproduced in a secondary online copy), and a few are quoted from another publication (marked "not read"). Wu's canal diameters could not be opened and are quoted second-hand. `how_read` in `literature/sources.csv` says how each source was read.
- **Places without published numbers.** No readable source gave the depth of the labial hollows and lingual fossae, the size of the mamelons, the enamel of premolars and canines site by site, or, except for the lower molars, the spacing of the junction's horns in millimetres. These follow textbook description, neighbouring teeth and estimates derived from published section areas.
- **Texture is relief only.** The mesh carries only relief that its grid can hold; `modelled_relief_mm` in each model file says what it carries. True perikymata spacing, enamel micro-roughness, junction scallops and tubules are finer than that and are recorded as material data for a renderer, not modelled. There are no colour or roughness maps.
- **Where a crown ends.** The crown's dentin-and-pulp volume, and the relative enamel thickness derived from it, are measured above a smooth surface spanned by the curved cervical line. The cited studies close their crowns at that line in ways of their own, which can move the volume by a few per cent, most on the anterior teeth.
- **Life size.** The models are at natural size, in millimetres. A print at this size needs a fine printer; teaching models are usually printed larger.
