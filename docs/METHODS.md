# Methods: how the designed teeth were made and checked

ToothForm Designed Teeth are thirty-two permanent teeth. Sixteen tooth types were each designed once by the generator in [`generator/`](../generator/README.md), as a right tooth with enamel, dentin and pulp, from textbook descriptions and published average dimensions. Each left tooth is the mirror image of its right tooth. They are **idealised forms**: not scans, not specimens, not measured from any real tooth, not reviewed by a dental anatomist and not validated. Where real teeth vary, one common form was chosen, and this document says which.

This record is engineering evidence. It sets each designed dimension beside the published values so that the two can be compared; it is not clinical or expert validation.

## Who made them, and how

- The generator was written by an AI assistant under the owner's direction, between 17 and 18 November 2026. The owner set the goals, looked at rounds of preview pictures and section drawings, asked for changes and accepted the results; the assistant wrote the code, set the control points from the textbook descriptions and dimensions, and read the sources.
- The literature was searched and read by AI research assistants under the same direction (below). Their findings are kept, with citations, in [`generator/research/`](../generator/research/) and [`generator/references.py`](../generator/references.py).
- During the design of the first three tooth types (maxillary central incisor #8, maxillary canine #6 and mandibular first molar #30), three scans of those teeth from an earlier version of the ToothForm app were looked at on screen as a visual yardstick. **No scan geometry was copied, traced or fitted**, and nothing in the generator reads a scan.
- The first three types were designed and accepted first; the other thirteen followed the same methods. The owner asked for the premolars' occlusal relief to match the mandibular first molar's, and for the premolar pulps to be built the way the first molar's is (chamber, slender horns, separate tapered canals).

## The sixteen tooth types

<!-- generated:tooth-types -->
| Type (right / left Universal number; FDI) | Built in | Form designed |
|---|---|---|
| Maxillary central incisor (#8 / #9; 11 / 21) | `design_incisor.py` | Fan-shaped pulp with three horns, one canal |
| Maxillary lateral incisor (#7 / #10; 12 / 22) | `design_incisors.py` | Rounder incisal angles, deeper lingual fossa with a small pit, slender root that leans distally |
| Maxillary canine (#6 / #11; 13 / 23) | `design_canine.py` | One cusp, lingual ridge between two fossae, the longest root |
| Maxillary first premolar (#5 / #12; 14 / 24) | `design_premolar.py` | Two cusps, mesial developmental depression, two roots dividing in the middle third, two canals |
| Maxillary second premolar (#4 / #13; 15 / 25) | `design_premolar.py` | Two nearly equal cusps, short central groove, one root with one oval canal |
| Maxillary first molar (#3 / #14; 16 / 26) | `design_molars.py` | Rhomboid crown, four cusps and a cusp of Carabelli, oblique ridge, three roots, four canals (the second mesiobuccal canal joins the first) |
| Maxillary second molar (#2 / #15; 17 / 27) | `design_molars.py` | Smaller distolingual cusp, no Carabelli cusp, roots closer together and inclined distally, three canals |
| Maxillary third molar (#1 / #16; 18 / 28) | `design_molars.py` | Smallest crown, roots fused into one tapering body, three canals |
| Mandibular central incisor (#25 / #24; 41 / 31) | `design_incisors.py` | Narrow symmetrical crown, root flattened mesiodistally, ribbon-shaped canal |
| Mandibular lateral incisor (#26 / #23; 42 / 32) | `design_incisors.py` | Slightly larger, distoincisal angle rounder, crown turned a little on its root |
| Mandibular canine (#27 / #22; 43 / 33) | `design_man_canine.py` | Longer, narrower crown, straight mesial outline, faint cingulum, grooved root |
| Mandibular first premolar (#28 / #21; 44 / 34) | `design_premolar.py` | Tall buccal cusp, small lingual cusp, crown tilted lingually, mesiolingual groove, one canal |
| Mandibular second premolar (#29 / #20; 45 / 35) | `design_premolar.py` | Three cusps with a Y-shaped groove pattern, one canal |
| Mandibular first molar (#30 / #19; 46 / 36) | `design_molar.py` | Five cusps, two roots, three canals |
| Mandibular second molar (#31 / #18; 47 / 37) | `design_molars.py` | Four cusps with a cross-shaped groove pattern, roots closer and more parallel, three canals |
| Mandibular third molar (#32 / #17; 48 / 38) | `design_molars.py` | Rounded four-cusp crown with a wrinkled table, roots fused and curved distally, two canals |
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

- **Outer form.** Each tooth is a set of smooth outlines (mesial, distal, facial and lingual, against height) with a rounded cross-section between them, plus surface anatomy added in millimetres. Cusped teeth have an occlusal table of cusp mounds and ridges meeting in valleys, with fissures, pits and supplemental grooves cut in; the premolars also have a closed rim of cusp ridges and marginal ridges. Multi-rooted teeth have a trunk that morphs into separate root lofts under a designed furcation roof, so each furcation entrance sits at its recorded distance from the cervical line.
- **Enamel and dentin.** The enamel–dentin junction is the outer surface moved inwards by a thickness map that falls to nothing at the cervical line. On the molars the enamel is thinnest directly over each dentin horn and thickens down the inclines; each cusp has its own recorded tip thickness.
- **Pulp.** Designed separately and kept a set distance inside the dentin. Cusped teeth have a chamber with a roof and a floor, slender horns aimed at the cusp tips and one tapering canal per orifice, joined to the chamber.
- **Dimensions.** Where the two standard tables differ (Wheeler's carving dimensions and Woelfel's measured averages), the design sits between them. The rule followed: slight variation between studies is acceptable; a design changes only where it misses a well-accepted average.
- **Natural irregularity and texture.** Each layer carries a very slight seeded irregularity, and each surface its own relief: enamel with perikymata whose depth follows the measured medians, a finer matte roughness on the root, a finely scalloped junction and a slightly uneven pulp wall. Occlusal tables are laid out on gently warped coordinates so the fissures wander. The seeds are fixed, so a rebuild gives the same teeth.
- **Meshes.** All four tissue interfaces are meshed in one pass (surface nets on a 0.05 mm grid for the detail level and 0.10 mm for the display level), so enamel, dentin and pulp share their boundaries exactly. The left tooth of each type is the right tooth mirrored across the plane x = 0, with the triangle winding reversed. [`DATA.md`](DATA.md) describes the files.

<!-- generated:results -->
## Designed against recorded dimensions

Built and measured 2026-11-18. Each tooth type's full table (designed value, recorded value, published spread, source, verdict) is in `literature/comparison/<type>.md`; every row is also in `literature/comparison/comparison_all.csv`.

| Tooth type | Comparisons | Inside the published spread | Outside it | No spread: match | No spread: differ |
|---|---|---|---|---|---|
| Maxillary central incisor | 101 | 54 | 3 | 26 | 18 |
| Maxillary lateral incisor | 63 | 33 | 4 | 18 | 8 |
| Maxillary canine | 100 | 61 | 2 | 26 | 11 |
| Maxillary first premolar | 60 | 48 | 1 | 9 | 2 |
| Maxillary second premolar | 46 | 31 | 0 | 12 | 3 |
| Maxillary first molar | 131 | 73 | 10 | 34 | 14 |
| Maxillary second molar | 55 | 37 | 1 | 5 | 12 |
| Maxillary third molar | 27 | 13 | 0 | 5 | 9 |
| Mandibular central incisor | 72 | 43 | 5 | 15 | 9 |
| Mandibular lateral incisor | 63 | 36 | 4 | 14 | 9 |
| Mandibular canine | 97 | 77 | 2 | 10 | 8 |
| Mandibular first premolar | 48 | 34 | 0 | 9 | 5 |
| Mandibular second premolar | 48 | 32 | 1 | 11 | 4 |
| Mandibular first molar | 125 | 83 | 2 | 33 | 7 |
| Mandibular second molar | 91 | 63 | 2 | 13 | 13 |
| Mandibular third molar | 25 | 12 | 0 | 6 | 7 |
| **All 16 types** | **1152** | **730** | **37** | **246** | **139** |

"Inside" means within two standard deviations, one interquartile range or the published range of that source. "Match" means within 0.15 mm or 5% (whichever is larger) of a value published without a spread.

### Rows outside a published spread

| Tooth type | Structure | Designed | Recorded | Published spread | Source |
|---|---|---|---|---|---|
| Maxillary central incisor | Pulp volume (mm³) | 12.18 | 5.61 | SD 2.04 | BaHattab2025 |
| Maxillary central incisor | Dentin wall, lingual, at the cervical line | 2.38 | 3.00 | SD 0.3 | Cureus2024 |
| Maxillary central incisor | Root surface area (mm²) | 221.37 | 152.44 | SD 29.27 | Martin2008 |
| Maxillary lateral incisor | Crown, mesiodistal | 6.62 | 7.20 | 7.07-7.38 | Magne2003_ante |
| Maxillary lateral incisor | Labial enamel 1 mm above the cervical line | 0.35 | 0.30 | SD 0.01 | Cho2010 |
| Maxillary lateral incisor | Labial enamel 5 mm above | 0.73 | 0.80 | SD 0.02 | Cho2010 |
| Maxillary lateral incisor | Proximal enamel at the distal contact | 0.76 | 1.01 | SD 0.12 | Harris1998 |
| Maxillary canine | Crown dentin and pulp volume (mm³) | 168.65 | 106.18 | SD 20.06 | BlascoMoreno2024 |
| Maxillary canine | Proximal enamel at the distal contact | 0.88 | 1.22 | SD 0.145 | VelliniFerreira2012 |
| Maxillary first premolar | Root surface area (mm²) | 265.75 | 175.69 | SD 34.08 | Martin2008 |
| Maxillary first molar | Enamel over the occlusal basin, mean | 1.23 | 1.36 | SD 0.012 | Kono2004_maxi |
| Maxillary first molar | Enamel at the mesiobuccal cusp tip | 0.86 | 1.17 | IQR 0.22 | Zhang2026 |
| Maxillary first molar | Enamel at the mesiolingual cusp tip | 1.46 | 1.93 | IQR 0.13 | Zhang2026 |
| Maxillary first molar | Enamel cusp tip db | 1.06 | 1.56 | IQR 0.31 | Zhang2026 |
| Maxillary first molar | Enamel cusp tip dl | 1.47 | 1.84 | IQR 0.30 | Zhang2026 |
| Maxillary first molar | Pulp chamber volume (mm³) | 29.62 | 7.75 | SD 2.88 | BaHattab2025_maxi |
| Maxillary first molar | Pulp volume (mm³) | 39.62 | 33.35 | SD 2.95 | Baltacioglu2018 |
| Maxillary first molar | Chamber md | 3.43 | 4.91 | SD 0.42 | Baltacioglu2018 |
| Maxillary first molar | Chamber bl | 4.98 | 3.14 | SD 0.47 | Baltacioglu2018 |
| Maxillary first molar | Canal orifices, distobuccal to palatal | 4.49 | 5.14 | 5.06-5.22 | Vhorkate2022 |
| Maxillary second molar | Canal orifices, distobuccal to palatal | 4.64 | 5.35 | 4.9-5.8 | Vhorkate2022 |
| Mandibular central incisor | Pulp volume (mm³) | 6.45 | 27.31 | SD 7.68 | Lima2020 |
| Mandibular central incisor | Pulp surface area (mm²) | 38.78 | 82.81 | SD 15.04 | Lima2020 |
| Mandibular central incisor | Proximal enamel at the distal contact | 0.81 | 0.68 | SD 0.06 | Iplinsky2024 |
| Mandibular central incisor | Dentin wall, lingual, at mid-root | 1.90 | 2.31 | SD 0.2 | AriliOzturk2024 |
| Mandibular central incisor | Root surface area (mm²) | 151.50 | 109.78 | SD 20.0 | Martin2008 |
| Mandibular lateral incisor | Pulp volume (mm³) | 8.99 | 35.88 | SD 11.11 | Lima2020 |
| Mandibular lateral incisor | Pulp surface area (mm²) | 47.43 | 97.64 | SD 18.83 | Lima2020 |
| Mandibular lateral incisor | Proximal enamel at the distal contact | 0.67 | 0.77 | SD 0.05 | Iplinsky2024 |
| Mandibular lateral incisor | Proximal enamel at the distal contact | 0.67 | 0.95 | SD 0.13 | Hall2007 |
| Mandibular canine | Pulp volume (mm³) | 17.08 | 50.00 | SD 11 | Kazmi2019 |
| Mandibular canine | Pulp volume (mm³) | 17.08 | 58.00 | SD 14 | Kazmi2019 |
| Mandibular second premolar | Overall length | 22.73 | 20.00 | SD 1.3 | Kulkarni2020 |
| Mandibular first molar | Enamel at the mesiobuccal cusp tip | 1.38 | 0.94 | SD 0.16 | SuwaKono2005 |
| Mandibular first molar | Pulp chamber volume (mm³) | 26.89 | 7.77 | SD 2.76 | BaHattab2025 |
| Mandibular second molar | Enamel over the occlusal basin, mean | 1.20 | 1.46 | SD 0.017 | Kono2004_mand |
| Mandibular second molar | Pulp floor to furcation | 3.18 | 2.24 | SD 0.47 | Azim2014 |
<!-- /generated:results -->

## How the comparison was made

- **Literature.** Two searches on 17 November 2026 collected the recorded values for the first three teeth. On 18 November five more searches covered the other thirteen teeth, tables that span all teeth (root surface areas, proximal enamel, volumes) and material properties; a sixth, in the verification pass, read Wheeler's chapter tables for nine teeth directly. Each entry records what was measured, how, on whom, and whether the source was read or only quoted.
- **Cleaned for publication.** For this dataset the records were cleaned without changing any value that remains: each source is cited as published; links to sites that republish textbook chapters, figures or tables, and to image hosts, were removed and replaced by a note of how the source was read; entries whose only source was unpublished course or lecture notes, or values seen only in search-result snippets of a study guide or student notes, were dropped; numbers were taken out of the form facts drawn from textbooks; and a value from a textbook is kept only where it is set against a design, as a row of a comparison or as a limit of the verification's dimension check. In numbers: 8 sources and their 36 entries were dropped (25 form facts and 11 values); 68 textbook values and 37 textbook or encyclopedia material values with nothing measured against them were left out; 22 textbook form facts lost their numbers; 6 sources that no longer supported anything were removed. Eleven comparison rows went with the dropped sources; nine came back with the same values from Wheeler's tables read directly, so the comparisons number 1,152 instead of 1,154. The comparison tables were regenerated and every remaining number checked against the originals: all match.
- **Repeated values.** Some studies were recorded by more than one search, under two keys, or twice under one key (Woelfel's tables of the first three tooth types, for example, and several root-surface-area tables of the mandibular second molar). 56 comparison rows repeat a value that the same study already supplies for the same structure. The tables keep every row as recorded; counting each study's value once per structure gives 1,096 comparisons, 681 of the 718 with a published spread inside it.
- **Measurement.** `measure.py` measures the built tooth, not the design numbers: crown and root dimensions, the cervical line, cusp tips and the distances between them, enamel thickness at set places, tissue volumes and areas, the pulp chamber, horns, orifices, canal diameters near the apex, furcation levels, root trunks and root divergence.
- **Like with like.** Studies differ in population, age and method (callipers on extracted teeth, radiographs, CBCT, micro-CT) and in where they measure from. Where a study measured from the central fossa or from the midpoint between the cusp tips, the model is measured the same way. A designed value can sit inside one study's spread and outside another's; both rows are shown.

## Verification pass (18 November 2026)

After all sixteen types were built, a further pass checked that they have the outcomes wanted. `verify_designed.py` reads the model files themselves for the connectivity, thickness, mirror and relief checks; the dimension, form and canal checks use the measurements that `measure.py` took from the built teeth and recorded in each design record. Its limits are working rules of the script, not published standards. Every type's full-resolution plate was also looked at again: the five views, the occlusal close-ups, both long sections and the cross-sections. The result is in `literature/comparison/verification.json`.

| Outcome wanted | How it was checked | Result |
|---|---|---|
| Enamel, dentin and pulp in every tooth, fitting exactly | Each tissue mesh closed; each of the four interfaces one connected piece, at both levels of detail | All 16 types: 0 open edges, one piece each (after the pulp fix below) |
| Textbook dimensions, full-length roots | Crown and root lengths, crown and cervical diameters and cervical-line curvature between Wheeler's table and Woelfel's averages (0.2 mm tolerance, 0.35 mm for the curvature) | All 16 types (after the mandibular second molar's distal root was lengthened, below) |
| Textbook form | Mesial and distal contact areas and the facial and lingual crests of curvature in the thirds of the crown where the recorded form facts place them | All 16 types |
| Sound tissue thicknesses | Thinnest enamel in the occlusal or incisal half; least dentin between pulp and root surface and between junction and pulp | Enamel 0.42–0.90 mm; pulp to root surface 0.37–0.60 mm; junction to pulp 0.95–1.58 mm |
| Chamber flowing into separate tapered canals | Pulp wall one piece; each canal ends 0.3–1.5 mm short of its apex; canal diameters 1–5 mm from the apex do not narrow towards the crown | All 16 types; the largest reversal is 0.05 mm, the size of the seeded unevenness of the pulp wall. For the third molars, whose roots are fused, `measure.py` finds no separate apex and places it 0.5 mm beyond each canal's end, so the distance to the apex was not tested on those four teeth |
| Occlusal anatomy at the level of #30 | Fine relief of each occlusal table (the surface seen from above minus the same map smoothed over about a millimetre) | Premolars and molars 0.157–0.208 mm rms, 0.83–1.11 times the mandibular first molar's 0.188 mm |
| Very slight irregularity on each layer | Each type built at 0.1 mm with and without its seeded irregularity; the difference measured on each layer (rms, and largest) | Root surface 0.023–0.035 mm (largest 0.07–0.13); crown walls 0.017–0.042 (0.04–0.11); occlusal tables 0.061–0.106 (0.23–0.53; #30 0.084 and 0.44); incisal parts of the anterior teeth 0.018–0.035 (0.04–0.07); junction 0.030–0.062 (0.10–0.37); pulp wall 0.016–0.041 (0.06–0.21) |
| Both sides | The left tooth read back and compared with the right tooth mirrored; the mesial axis recorded | Exact in all 16 pairs |
| Material and optical data attached | The material block present in each model file | All files |

**Found and fixed**

- **Detached specks of pulp in the two canines.** At 0.05 mm the maxillary canine's pulp had seven flat flakes just above the tip of its horn (2.8 mm² of surface, almost no volume) and the mandibular canine one. They came from sampling the pulp outline beyond its capped tip. The generator now keeps the pulp as one connected space; both canines were rebuilt. Nothing else in them changed: the outer form, enamel and junction have the same triangle counts and measurements, the pulp is about 0.08 and 0.05 mm shorter, and the least dentin between junction and pulp now reads 1.58 and 1.32 mm instead of the 0.90 and 0.88 mm that the flakes produced.
- **Mandibular second molar, distal root.** It measured 12.64 mm; Woelfel gives 13.0 mm for the distal root and Wheeler's table one root length of 13.0 mm. The root and its canal were lengthened to 13.00 mm and the tooth rebuilt.
- **Mandibular second molar, section drawing.** The plate's mesiodistal section showed a spur of dentin where the distal canal meets the chamber. Straight slices showed a clean chamber: the curved path the section is drawn along left the chamber before reaching the canal. The path was corrected; the tooth itself was not at fault.
- **Wheeler's tables read directly.** The first run flagged dimensions on three types (mandibular canine, second and third molars); apart from the distal root above, the flags came from having only one of the two tables recorded for a measurement. The chapter tables for the incisors, canines and mandibular molars were then read and 34 values added. The mandibular central incisor's chapter table gives a crown length of 9.5 mm, where the table recorded earlier gives 9.0 mm; both rows are kept, and the design (9.04 mm) sits between Woelfel's 8.8 mm and those.
- **Two false alarms from the checks themselves**, corrected in the script: the seeded-irregularity measure read 0.76 mm on the maxillary second premolar's pulp, on the axis of an apical canal one voxel wide where the comparison field is not a distance (those voxels are now left out and counted); and the first canal-taper tolerance was tighter than the seeded unevenness of the pulp wall.

**Looked at and left**

- The mandibular canine's mesial contact reads 69% of the crown's height, just inside the incisal third. Its mesial outline is nearly straight, as the textbook describes, so the most mesial point is poorly defined; by eye the mesioincisal angle sits near 78%.
- The cusp tips of both canines narrow slightly just below the tip in the proximal views.
- Third molars remain the least certain forms (fused roots, four cusps).

This pass is engineering evidence. It does not replace a review by a dental anatomist.

## Changes made because of a recorded value

- **Maxillary first molar:** cusp tips moved until the six cusp-to-cusp distances matched the one study that reports them (Kanazawa 1988), and the thin mesiobuccal cusp-tip enamel (about 0.85 mm) was reproduced.
- **Maxillary first premolar:** chamber roof and floor and the level of the bifurcation set to the one CBCT study of two-rooted teeth; the mesial concavity deepened to the recorded 0.96 mm; the palatal root shortened.
- **Second and third molars:** enamel thinned after the first build came out thicker than the micro-CT averages.
- **Premolars:** enamel thinned to sit between the canine and the first molar; no premolar enamel averages were found in a readable source.
- **Lower incisors and canine:** cervical-line curvature, proximal enamel and pulp size adjusted towards the recorded values.
- **Mandibular second molar:** distal root lengthened from 12.64 to 13.00 mm in the verification pass, to the length both standard tables give.

## Known differences from the recorded values

- **Pulp volumes sit inside a wide published scatter.** The designed pulps follow the recorded canal diameters near the apex and the recorded chamber landmarks. They are larger than 15 of the 25 published means they are compared with (for the maxillary central incisor up to about twice one CBCT mean) and smaller than the other 10; against two studies of the lower incisors and canine (Lima 2020, micro-CT; Kazmi 2019, CBCT of young adults) they are 51–76% smaller. Published volumes disagree with each other by a factor of several (for the mandibular canine, 11–13 mm³ by micro-CT against 35–58 mm³ by CBCT), and they come from teeth of mixed age, in which secondary dentin has narrowed the pulp.
- **Root surface area** is within about 15% of the classic membrane measurements (Jepsen 1963: −9% to +14%) and of most CBCT and micro-CT studies, but 26–51% above one CBCT study (Martin 2008), 26–102% above one older textbook table (Tylman 1960, as Jepsen tabulates it) and 30% above one study of the mandibular second molar (Chung 1993).
- **Proximal enamel at the contacts** sits between radiographic studies (thinner) and CBCT studies (thicker), which differ by up to 0.4 mm for the same tooth.
- **Cusp-tip enamel of the maxillary first molar** follows the micro-CT study of adult teeth and is thinner than a CBCT study of children's unworn molars.
- **Pulp chamber size of the maxillary first molar** agrees with the recorded orifice spacing; one micro-CT study gives a chamber "length" and "width" that fit the model only if they are read as buccolingual and mesiodistal.
- **Not measured against anything:** lingual fossa depth, marginal ridge heights, and most cusp heights, intercusp distances and pulp dimensions of the premolars and of the second and third molars. No readable source gave numbers; these follow textbook description and the neighbouring teeth.

## Limits

- **Not validated.** The forms follow textbook descriptions as read by the generator's author, an AI assistant. No dental anatomist has checked the outlines, the occlusal anatomy, the junction or the pulp.
- **One ideal each.** These are single idealised teeth, not statistical means of a measured population, and one common form was chosen wherever teeth vary.
- **Left teeth are mirrors.** A real dentition is not perfectly symmetrical.
- **Simplified structures.** There is no separate cementum layer (the root surface is the dentin surface; cementum thickness is recorded in the material data), no accessory or lateral canals, no apical delta, and the canals stop short of the apex instead of opening at a foramen. Mesial canals of the lower molars are two separate canals without an isthmus.
- **Sources.** Not every source was read in full: some values come from abstracts, some from textbook tables, and a few are quoted from another publication (marked "not read"). Wu's canal diameters could not be opened and are quoted second-hand.
- **Texture is relief only.** The mesh carries relief down to about 0.2 mm. True perikymata spacing, enamel micro-roughness, junction scallops and tubules are finer than that and are recorded as material data for a renderer, not modelled. There are no colour or roughness maps.
- **Life size.** The models are at natural size, in millimetres. A print at this size needs a fine printer; teaching models are usually printed larger.
