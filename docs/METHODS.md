# Methods: how the designed teeth were made and checked

> **Version 2.0.0.** The models, measurements, comparison tables and counts here describe the build of 2026-11-29, the second generation of the designs, and change with every build.

ToothForm Designed Teeth are thirty-two permanent teeth. Sixteen tooth types were each designed once by the generator in [`generator/`](../generator/README.md), as a right tooth with enamel, dentin and pulp, from textbook descriptions and published average dimensions. Each left tooth is the mirror image of its right tooth. They are **idealised forms**: not scans, not specimens, not measured from any real tooth, not reviewed by a dental anatomist and not validated. Where real teeth vary, one common form was chosen, and this document says which.

This record is engineering evidence. It sets each designed dimension beside the published values so that the two can be compared; it is not clinical or expert validation.

## Who made them, and how

- The generator was written by an AI assistant under the owner's direction, between 17 and 18 November 2026, and revised it on 29 November (below). The owner set the goals, looked at rounds of preview pictures and section drawings, asked for changes and accepted the results; the assistant wrote the code, set the control points from the textbook descriptions and dimensions, and read the sources.
- The literature was searched and read by AI research assistants under the same direction (below). Their findings are kept, with citations, in [`generator/research/`](../generator/research/) and [`generator/references.py`](../generator/references.py).
- During the design of the first three tooth types (maxillary central incisor #8, maxillary canine #6 and mandibular first molar #30), three scans of those teeth from an earlier version of the ToothForm app were looked at on screen as a visual yardstick. **No scan geometry was copied, traced or fitted**, and nothing in the generator reads a scan.
- The first three types were designed and accepted first; the other thirteen followed the same methods. The owner asked for the premolars' occlusal relief to match the mandibular first molar's, and for the premolar pulps to be built the way the first molar's is (chamber, slender horns, separate tapered canals). The revision of 29 November later gave every chamber broad-based horns and took the chamber floor out of the single-canal premolars (Pulp, under [Method in brief](#method-in-brief)).
- On 29 November 2026 the designs were revised into a second generation. AI reviewers had measured the first build against the literature without changing it; their findings were not independently verified, so each was measured again on the designs before anything was changed. The owner asked for particular care with the pulps of the multi-rooted teeth and for the anatomy to stay ideal for study, with adjacent canals kept separate. What changed is in [the record of that revision](history/2026-11-29-second-generation.md).

## The sixteen tooth types

<!-- generated:tooth-types -->
| Type (right / left Universal number; FDI) | Built in | Form designed |
|---|---|---|
| Maxillary central incisor (#8 / #9; 11 / 21) | `design_incisor.py` | Fan-shaped pulp with three horns, one canal |
| Maxillary lateral incisor (#7 / #10; 12 / 22) | `design_incisors.py` | Rounder incisal angles, deeper lingual fossa with a small pit, slender root whose apex curves distally |
| Maxillary canine (#6 / #11; 13 / 23) | `design_canine.py` | One cusp, lingual ridge between two fossae, the longest root |
| Maxillary first premolar (#5 / #12; 14 / 24) | `design_premolar.py` | Two cusps, mesial developmental depression, two roots dividing in the middle third, two canals |
| Maxillary second premolar (#4 / #13; 15 / 25) | `design_premolar.py` | Two nearly equal cusps, short central groove, one root with one oval canal |
| Maxillary first molar (#3 / #14; 16 / 26) | `design_molars.py` | Rhomboid crown, four cusps and a cusp of Carabelli, oblique ridge, three roots, four canals (the second mesiobuccal canal joins the first) |
| Maxillary second molar (#2 / #15; 17 / 27) | `design_molars.py` | Smaller distolingual cusp, no Carabelli cusp, roots closer together and inclined distally, three canals |
| Maxillary third molar (#1 / #16; 18 / 28) | `design_molars.py` | Smallest crown, roots fused into one tapering body, three canals |
| Mandibular central incisor (#25 / #24; 41 / 31) | `design_incisors.py` | Narrow symmetrical crown, root flattened mesiodistally, ribbon-shaped canal |
| Mandibular lateral incisor (#26 / #23; 42 / 32) | `design_incisors.py` | Slightly larger, distoincisal angle rounder, crown turned a little on its root |
| Mandibular canine (#27 / #22; 43 / 33) | `design_man_canine.py` | Longer, narrower crown, straight mesial outline, cusp tip a little lingual of the root axis, faint cingulum, grooved root |
| Mandibular first premolar (#28 / #21; 44 / 34) | `design_premolar.py` | Tall buccal cusp, small lingual cusp, crown tilted lingually, mesiolingual groove, one canal |
| Mandibular second premolar (#29 / #20; 45 / 35) | `design_premolar.py` | Three cusps with a Y-shaped groove pattern, one canal |
| Mandibular first molar (#30 / #19; 46 / 36) | `design_molar.py` | Five cusps, two roots, the mesial one curved distally, three canals |
| Mandibular second molar (#31 / #18; 47 / 37) | `design_molars.py` | Four cusps with a cross-shaped groove pattern, roots closer, more parallel and inclined distally, three canals |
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
- **Pulp.** Designed separately and kept a set distance inside the dentin. The chamber of a tooth with more than one canal is a reduced copy of the crown: its roof sags between broad-based horns that point at the cusp tips, its walls converge to a convex floor drawn through the canal orifices, and grooves on the floor join the orifices. Each canal funnels out of an angle of the floor and tapers to its apex. The canals are kept separate, as the ideal form for study: canals that share a root are not joined by an isthmus, and in the fused roots of the third molars they draw together and end side by side just short of the one apex. The one exception is the chosen form of the maxillary first molar, whose second mesiobuccal canal runs into the first.
- **Dimensions.** Where the two standard tables differ (Wheeler's carving dimensions and Woelfel's measured averages), the design sits between them. The rule followed: slight variation between studies is acceptable; a design changes only where it misses a well-accepted average.
- **Natural irregularity and texture.** Each layer carries a very slight seeded irregularity, and each surface its own relief: enamel with perikymata whose depth follows the measured medians, a finer matte roughness on the root, a finely scalloped junction and a slightly uneven pulp wall. Occlusal tables are laid out on gently warped coordinates so the fissures wander. The seeds are fixed, so a rebuild from the same sources on the same platform gives the same teeth.
- **Meshes.** All four tissue interfaces are meshed in one pass (surface nets on a 0.05 mm grid for the detail level and 0.10 mm for the display level), so enamel, dentin and pulp share their boundaries exactly. The left tooth of each type is the right tooth mirrored across the plane x = 0, with the triangle winding reversed. [`DATA.md`](DATA.md) describes the files.

<!-- generated:results -->
## Designed against recorded dimensions

Built and measured 2026-11-29. Each tooth type's full table (designed value, recorded value, published spread, source, verdict) is in `literature/comparison/<type>.md`; every row is also in `literature/comparison/comparison_all.csv`.

| Tooth type | Comparisons | Inside the published spread | Outside it | No spread: match | No spread: differ |
|---|---|---|---|---|---|
| Maxillary central incisor | 101 | 54 | 3 | 24 | 20 |
| Maxillary lateral incisor | 63 | 32 | 5 | 16 | 10 |
| Maxillary canine | 100 | 61 | 2 | 26 | 11 |
| Maxillary first premolar | 60 | 48 | 1 | 10 | 1 |
| Maxillary second premolar | 46 | 31 | 0 | 12 | 3 |
| Maxillary first molar | 131 | 74 | 9 | 32 | 16 |
| Maxillary second molar | 55 | 38 | 0 | 6 | 11 |
| Maxillary third molar | 27 | 13 | 0 | 6 | 8 |
| Mandibular central incisor | 72 | 44 | 4 | 15 | 9 |
| Mandibular lateral incisor | 63 | 38 | 2 | 14 | 9 |
| Mandibular canine | 97 | 77 | 2 | 11 | 7 |
| Mandibular first premolar | 48 | 34 | 0 | 10 | 4 |
| Mandibular second premolar | 48 | 32 | 1 | 11 | 4 |
| Mandibular first molar | 125 | 84 | 1 | 34 | 6 |
| Mandibular second molar | 91 | 64 | 1 | 13 | 13 |
| Mandibular third molar | 25 | 12 | 0 | 5 | 8 |
| **All 16 types** | **1152** | **736** | **31** | **245** | **140** |

"Inside" means within two standard deviations, one interquartile range or the published range of that source. "Match" means within 0.15 mm or 5% (whichever is larger) of a value published without a spread.

### Rows outside a published spread

| Tooth type | Structure | Designed | Recorded | Published spread | Source |
|---|---|---|---|---|---|
| Maxillary central incisor | Pulp volume (mm³) | 12.39 | 5.61 | SD 2.04 | BaHattab2025 |
| Maxillary central incisor | Dentin wall, lingual, at the cervical line | 2.39 | 3.00 | SD 0.3 | Cureus2024 |
| Maxillary central incisor | Root surface area (mm²) | 220.72 | 152.44 | SD 29.27 | Martin2008 |
| Maxillary lateral incisor | Crown, mesiodistal | 6.69 | 7.20 | 7.07-7.38 | Magne2003_ante |
| Maxillary lateral incisor | Labial enamel 1 mm above the cervical line | 0.36 | 0.30 | SD 0.01 | Cho2010 |
| Maxillary lateral incisor | Labial enamel 3 mm above | 0.63 | 0.55 | SD 0.03 | Cho2010 |
| Maxillary lateral incisor | Labial enamel 5 mm above | 0.75 | 0.80 | SD 0.02 | Cho2010 |
| Maxillary lateral incisor | Proximal enamel at the distal contact | 0.73 | 1.01 | SD 0.12 | Harris1998 |
| Maxillary canine | Crown dentin and pulp volume (mm³) | 165.76 | 106.18 | SD 20.06 | BlascoMoreno2024 |
| Maxillary canine | Proximal enamel at the distal contact | 0.88 | 1.22 | SD 0.145 | VelliniFerreira2012 |
| Maxillary first premolar | Root surface area (mm²) | 261.78 | 175.69 | SD 34.08 | Martin2008 |
| Maxillary first molar | Enamel over the occlusal basin, mean | 1.23 | 1.36 | SD 0.012 | Kono2004_maxi |
| Maxillary first molar | Enamel at the mesiobuccal cusp tip | 0.85 | 1.17 | IQR 0.22 | Zhang2026 |
| Maxillary first molar | Enamel at the mesiolingual cusp tip | 1.49 | 1.93 | IQR 0.13 | Zhang2026 |
| Maxillary first molar | Enamel cusp tip db | 1.20 | 1.56 | IQR 0.31 | Zhang2026 |
| Maxillary first molar | Pulp chamber volume (mm³) | 31.10 | 7.75 | SD 2.88 | BaHattab2025_maxi |
| Maxillary first molar | Pulp volume (mm³) | 42.36 | 33.35 | SD 2.95 | Baltacioglu2018 |
| Maxillary first molar | Chamber md | 3.13 | 4.91 | SD 0.42 | Baltacioglu2018 |
| Maxillary first molar | Chamber bl | 4.78 | 3.14 | SD 0.47 | Baltacioglu2018 |
| Maxillary first molar | Canal orifices, distobuccal to palatal | 4.62 | 5.14 | 5.06-5.22 | Vhorkate2022 |
| Mandibular central incisor | Pulp volume (mm³) | 6.35 | 27.31 | SD 7.68 | Lima2020 |
| Mandibular central incisor | Pulp surface area (mm²) | 38.26 | 82.81 | SD 15.04 | Lima2020 |
| Mandibular central incisor | Proximal enamel at the mesial contact | 0.69 | 0.98 | SD 0.14 | GonzalezGarcia2025 |
| Mandibular central incisor | Root surface area (mm²) | 151.43 | 109.78 | SD 20.0 | Martin2008 |
| Mandibular lateral incisor | Pulp volume (mm³) | 9.03 | 35.88 | SD 11.11 | Lima2020 |
| Mandibular lateral incisor | Pulp surface area (mm²) | 47.38 | 97.64 | SD 18.83 | Lima2020 |
| Mandibular canine | Pulp volume (mm³) | 17.38 | 50.00 | SD 11 | Kazmi2019 |
| Mandibular canine | Pulp volume (mm³) | 17.38 | 58.00 | SD 14 | Kazmi2019 |
| Mandibular second premolar | Overall length | 22.80 | 20.00 | SD 1.3 | Kulkarni2020 |
| Mandibular first molar | Pulp chamber volume (mm³) | 27.10 | 7.77 | SD 2.76 | BaHattab2025 |
| Mandibular second molar | Enamel over the occlusal basin, mean | 1.26 | 1.46 | SD 0.017 | Kono2004_mand |
<!-- /generated:results -->

## How the comparison was made

- **Literature.** Two searches on 17 November 2026 collected the recorded values for the first three teeth. On 18 November five more searches covered the other thirteen teeth, tables that span all teeth (root surface areas, proximal enamel, volumes) and material properties; a sixth, in the verification pass, read Wheeler's chapter tables for nine teeth directly. Each entry records what was measured, how, on whom, and whether the source was read or only quoted.
- **Cleaned for publication.** For this dataset the records were cleaned without changing any value that remains: each source is cited as published; links to sites that republish textbook chapters, figures or tables, and to image hosts, were removed and replaced by a note of how the source was read; entries whose only source was unpublished course or lecture notes, or values seen only in search-result snippets of a study guide or student notes, were dropped; numbers were taken out of the form facts drawn from textbooks; and a value from a textbook is kept only where it is set against a design, as a row of a comparison or as a limit of the verification's dimension check. A source that nothing uses any more is removed; a test fails if one is left. What the clean-up of 18 November dropped is counted in [the record of that build](history/2026-11-18-build.md).
- **Repeated values.** Some studies were recorded by more than one search, under two keys, or twice under one key. A row repeats an earlier one when both have the same tooth type, measurement and value and come from the same published work: the same DOI or PubMed link or, where there is no link, the same citation. In this build <!-- generated:repeated-rows -->58 comparison rows repeat a value that the same published work already supplies for the same structure (52 under another source key, 6 under the same key)<!-- /generated:repeated-rows -->. The tables keep every row as recorded; counting each repeated value once gives <!-- generated:comparison-counts-once -->1,094 comparisons, 685 of the 716 with a published spread inside it<!-- /generated:comparison-counts-once -->.
- **Measurement.** `measure.py` measures the built tooth, not the design numbers: crown and root dimensions, the cervical line, cusp tips and the distances between them, enamel thickness at set places, tissue volumes and areas, the pulp chamber, horns, orifices, canal diameters near the apex, furcation levels, root trunks and root divergence.
- **Like with like.** Studies differ in population, age and method (callipers on extracted teeth, radiographs, CBCT, micro-CT) and in where they measure from. Where a study measured from the central fossa or from the midpoint between the cusp tips, the model is measured the same way. A designed value can sit inside one study's spread and outside another's; both rows are shown.
- **Verdicts.** Each row's verdict names what was tested (for example "within 2 SD" or "within 0.15 mm or 5%"); [`DATA.md`](DATA.md#literature) defines each one and says which count as inside, outside, match and differ.

## Verification pass

After all sixteen types are built, a further pass checks that they have the outcomes wanted. `verify_designed.py` reads the model files themselves for the connectivity, thickness, mirror and relief checks; the dimension, form and canal checks use the measurements that `measure.py` took from the built teeth and recorded in each design record. Its limits are working rules of the script, not published standards. Each type's plate is also looked at by a person: the five views, the occlusal close-ups, both long sections and the cross-sections. The result is in `literature/comparison/verification.json`, which names the checks: <!-- generated:verification-checks -->`dimensions`, `form`, `meshes`, `enamel`, `dentin`, `canals`, `mirror`, `materials`, `occlusal`<!-- /generated:verification-checks -->.

| Check | Outcome wanted | How it is checked |
|---|---|---|
| `meshes` | Enamel, dentin and pulp in every tooth, fitting exactly | Each tissue mesh closed; each of the four interfaces one connected piece, at both levels of detail |
| `dimensions` | Textbook dimensions, full-length roots | Crown and root lengths, crown and cervical diameters and cervical-line curvature between Wheeler's table and Woelfel's averages (0.2 mm tolerance, 0.35 mm for the curvature) |
| `form` | Textbook form | Mesial and distal contact areas and the facial and lingual crests of curvature in the thirds of the crown where the recorded form facts place them |
| `enamel` | No thin spot in the enamel | Thinnest enamel in the occlusal or incisal half at least 0.30 mm |
| `dentin` | Sound dentin around the pulp | The pulp at least 0.25 mm from the root surface and 0.8 mm from the enamel–dentin junction |
| `canals` | Chamber flowing into tapered canals | Each canal ends 0.3–1.5 mm short of its apex; its diameters 1–5 mm from the apex do not narrow towards the crown by more than 0.10 mm. For the third molars, whose roots are fused, the distance is taken to the one apex of the root body |
| `mirror` | Both sides | The left tooth read back and compared with the right tooth mirrored; the mesial axis recorded |
| `materials` | Material and optical data attached | The material block present in each model file |
| `occlusal` | Occlusal anatomy at the level of #30 | Fine relief of each premolar and molar occlusal table (the surface seen from above minus the same map smoothed over about a millimetre) between 0.75 and 1.6 times the mandibular first molar's |
| (with `--relief`) | Very slight irregularity on each layer | Each type built at 0.1 mm with and without its seeded irregularity; the difference measured on each layer (rms, and largest). Recorded, not passed or failed |
| `checksums` | The files are the ones listed | Only when the pass is run on the repository (`--dataset`): every model file present matches `SHA256SUMS` |

Result for the build described here: <!-- generated:verification-result -->16 tooth types, 9 checks each: all pass<!-- /generated:verification-result -->. Thinnest tissues: <!-- generated:verification-thickness -->Enamel 0.38–0.89 mm; pulp to root surface 0.37–0.56 mm; junction to pulp 0.95–1.50 mm<!-- /generated:verification-thickness -->. Largest narrowing of a canal towards the crown: <!-- generated:verification-canals -->0.08 mm<!-- /generated:verification-canals -->, the size of the seeded unevenness of the pulp wall. Occlusal fine relief: <!-- generated:verification-occlusal -->Premolars and molars 0.150–0.220 mm rms, 0.77–1.13 times the mandibular first molar's 0.194 mm<!-- /generated:verification-occlusal -->. Seeded irregularity, rms and largest: <!-- generated:verification-relief -->Root surface 0.024–0.036 mm (largest 0.07–0.13); crown walls 0.019–0.038 (0.05–0.09); occlusal tables 0.067–0.128 (0.26–0.77; #30 0.086 and 0.41); incisal parts of the anterior teeth 0.014–0.033 (0.04–0.09); junction 0.026–0.084 (0.08–0.45); pulp wall 0.015–0.040 (0.06–0.27)<!-- /generated:verification-relief -->.

What the pass of 18 November found and fixed, what was looked at and left, and which designs were changed because of a recorded value are in [the record of that build](history/2026-11-18-build.md); what the revision of 29 November changed is in [its record](history/2026-11-29-second-generation.md).

This pass is engineering evidence. It does not replace a review by a dental anatomist.

## Known differences from the recorded values

The rows of the current build that fall outside a published spread are listed in the results table above; the figures for the build of 18 November are in [its record](history/2026-11-18-build.md). The main kinds of difference are these:

- **Pulp volumes sit inside a wide published scatter.** The designed pulps follow the recorded canal diameters near the apex and the recorded chamber landmarks, so they are larger than some published means (the first molars and the maxillary central incisor against micro-CT and one CBCT study) and much smaller than others (the mandibular anterior teeth against CBCT studies). Published volumes disagree with each other by a factor of several between micro-CT and CBCT, and they come from teeth of mixed age, in which secondary dentin has narrowed the pulp.
- **Root surface area.** The classic membrane measurements, CBCT and micro-CT studies and an older textbook table disagree among themselves; a designed area can be close to some and well above others.
- **Proximal enamel at the contacts.** Radiographic studies give thinner values and CBCT studies thicker ones, differing by up to 0.5 mm for the same tooth. The designs sit inside the spread of most of them; the comparison tables list the rows that do not.
- **Cusp-tip enamel of the maxillary first molar** follows the micro-CT study of adult teeth and is thinner than a CBCT study of children's unworn molars.
- **Pulp chamber size of the maxillary first molar** agrees with the recorded orifice spacing; one micro-CT study gives a chamber "length" and "width" that fit the model only if they are read as buccolingual and mesiodistal.
- **Values with a very narrow published spread.** A few studies give standard deviations of 0.01 to 0.03 mm (labial enamel of the maxillary lateral incisor, mean enamel thickness over the molars' occlusal basin). A design within 0.1 mm of such a mean still falls outside its spread, and the seeded irregularity alone moves a point thickness by several hundredths of a millimetre.
- **Rows with a single source.** Some values are compared with one study only (for example the lingual dentin wall of the maxillary central incisor at the cervical line, the overall length of the mandibular second premolar, or the crown width of the maxillary lateral incisor in one sample). There the design follows the textbook dimensions or the other measurements of the same tooth.
- **Not measured against anything:** lingual fossa depth, marginal ridge heights, and most cusp heights, intercusp distances and pulp dimensions of the premolars and of the second and third molars. No readable source gave numbers; these follow textbook description and the neighbouring teeth.

## Limits

- **Not validated.** The forms follow textbook descriptions as read by the generator's author, an AI assistant. No dental anatomist has checked the outlines, the occlusal anatomy, the junction or the pulp.
- **One ideal each.** These are single idealised teeth, not statistical means of a measured population, and one common form was chosen wherever teeth vary.
- **Left teeth are mirrors.** A real dentition is not perfectly symmetrical.
- **Ideal forms for study.** Where real teeth commonly show an irregularity (an isthmus between two canals of one root, a C-shaped canal in fused roots, an accessory canal), the designs keep the clean form.
- **Simplified structures.** There is no separate cementum layer (the root surface is the dentin surface; cementum thickness is recorded in the material data), no accessory or lateral canals, no apical delta, and the canals stop short of the apex instead of opening at a foramen. Canals that share a root are separate canals without an isthmus, a fin or any other connection (the one exception is the maxillary first molar's second mesiobuccal canal, which runs into the first), although such connections are common in real teeth; the canals of the third molars' fused roots are separate too.
- **Sources.** Not every source was read in full: some values come from abstracts, some from textbook tables (several as reproduced in a secondary online copy), and a few are quoted from another publication (marked "not read"). Wu's canal diameters could not be opened and are quoted second-hand. `how_read` in `literature/sources.csv` says how each source was read.
- **Texture is relief only.** The mesh carries only relief that its grid can hold; `modelled_relief_mm` in each model file says what it carries. True perikymata spacing, enamel micro-roughness, junction scallops and tubules are finer than that and are recorded as material data for a renderer, not modelled. There are no colour or roughness maps.
- **Meshing concessions.** Just above the cervical line the junction steps about 0.13 mm inside the line of the root surface, so that the enamel margin is thick enough for the grid to hold; with the enamel removed this shows as a faint collar on the dentin. The tissue solids are closed, but a few edges are shared by more than two triangles and there are small self-intersections, so a strict manifold test fails; the counts are in each design record.
- **Crown volumes are cut by a plane.** The crown's dentin-and-pulp volume and the relative enamel thickness derived from it are measured above a horizontal plane at the facial cervical line, not above the curved cervical line the cited studies use; on the anterior teeth, whose cervical line curves most, this reads high.
- **Life size.** The models are at natural size, in millimetres. A print at this size needs a fine printer; teaching models are usually printed larger.
