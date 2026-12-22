# Data: files, units, frame and fields

Everything here describes designed models: idealised teeth written by the generator, not scans or measurements of real teeth. See [`METHODS.md`](METHODS.md) for how they were made.

> **Version 3.0.0.** The layout, file names and field names described here are meant to stay. The values in the files are not: they describe the build of 2026-12-22, the third generation of the designs, and change whenever the designs are revised.

## Units and frame

- **Units.** Millimetres everywhere (volumes in mm³, areas in mm², angles in degrees where a key ends in `_deg`). The glTF files store millimetres; their root node scales to metres for glTF viewers (below). The STL files are in millimetres.
- **Frame of each tooth.** Right-handed. **+Z points to the occlusal surface or incisal edge** and **+Y to the facial (labial or buccal) side**. The origin is on the root axis at the level of the facial cervical line (z = 0 there; the crown is at z > 0 and the root at z < 0). Every tooth, upper or lower, is stored crown up in its own frame: to place a maxillary tooth as it sits in the mouth, turn it over.
- **Mesial direction.** +X is mesial for upper-right and lower-left teeth and distal for upper-left and lower-right teeth. Each file says which: `extras.mesial_axis` in the glTF file and `mesial_axis` in `tooth_NN.json` (`+X` or `-X`).
- **glTF root node.** The four meshes hang under one root node whose matrix (column-major) is `[0.001,0,0,0, 0,0,-0.001,0, 0,0.001,0,0, 0,0,0,1]`: millimetres become metres and the tooth's +Z (occlusal) becomes glTF's +Y (up); the tooth's +Y (facial) becomes glTF's −Z. Read the accessor data directly to get millimetres in the tooth's own frame.

## The four interfaces and the three solids

Four surfaces separate air, enamel, dentin and pulp. The enamel surface, the root surface and the junction are cut along the cervical line and joined to one polyline, so all three end on exactly the same vertices there; the pulp wall is a closed surface of its own inside the dentin.

| Interface (mesh name) | Between | Stored normal points |
|---|---|---|
| `enamel_surface` | air and enamel (the crown's outer surface) | out of the enamel, into air |
| `root_surface` | air and dentin (the root's outer surface; there is no separate cementum layer) | out of the dentin, into air |
| `dej` | enamel and dentin (the enamel–dentin junction) | out of the dentin, into the enamel |
| `pulp_wall` | dentin and pulp (the walls of the chamber and canals) | out of the pulp, into the dentin |

The triangles of each interface are wound counter-clockwise when seen from the side the normal points to. The solids are unions of interfaces; where an interface's normal points into the solid, its triangles are used reversed:

| Solid | Made of | Notes |
|---|---|---|
| Whole tooth | `enamel_surface` + `root_surface` | the closed outer surface (the STL default) |
| Enamel | `enamel_surface` + `dej` reversed | a shell over the crown |
| Dentin | `root_surface` + `dej` + `pulp_wall` reversed | hollow where the pulp is |
| Pulp | `pulp_wall` | chamber and canals; each canal ends about a tenth of a millimetre under the dimple of its foramen, 0.3–1.5 mm from the root's tip, so the pulp's surface is closed and does not open to the outside |

The three solids fit together with no gap or overlap. Each is closed and manifold: every edge is met by exactly two triangles. The design records count the exceptions (`open_edges`, `overshared_edges`); both are 0 in this build.

## Left teeth are mirror images

Each tooth type was designed once, as a right tooth. The left tooth is that tooth mirrored across the plane x = 0: every x coordinate and every normal's x component negated, and every triangle's corner order reversed so that it still faces outwards. Nothing else differs: the left and right files hold the same numbers of vertices and triangles, and their measurements are identical. `tooth_NN.json` names the right tooth a left one mirrors (`mirror_of`); the tests check every pair.

## Files

| Path | Format | What it holds |
|---|---|---|
| `teeth/NN_<name>/tooth_NN_display.glb` | glTF 2.0 binary | The model at the display level (0.10 mm grid) |
| `teeth/NN_<name>/tooth_NN_detail.glb` | glTF 2.0 binary | The model at the detail level (0.05 mm grid); not in the repository: published as a release file, and written by every build |
| `teeth/NN_<name>/tooth_NN_display.stl` | binary STL | The whole-tooth surface at the display level; not in the repository: published as a release file, and written by `tools/export_stl.py` |
| `teeth/NN_<name>/tooth_NN.json` | JSON | Identity, measured dimensions, form and anatomy notes of one tooth |
| `teeth/index.csv` | CSV | One row per tooth |
| `designs/<type>/<type>_design.json` | JSON | The full design record of a tooth type |
| `designs/<type>/<type>_plate.png` | PNG | Views, layers and sections of a tooth type |
| `literature/` | CSV, JSON, Markdown | Recorded values, sources, form facts, comparison tables and the verification result |
| `materials/` | JSON, CSV | Material and optical properties with sources |
| `anatomy/` | JSON | Development ages, anatomy notes, root and canal prevalence, glossary, dimension tables |
| `generator/research/*.json` | JSON | The literature records the generator loads |
| `SHA256SUMS` | text | SHA-256 of every model file, in the format of `shasum -a 256` and `sha256sum` |

NN is the Universal number with two digits (01–32); `<name>` is, for example, `maxillary_right_central_incisor`; `<type>` is a tooth-type key such as `max_central` or `man_m2` (the list is in `generator/teeth.py`).

### glTF files

- **Meshes.** Four, named `enamel_surface`, `root_surface`, `dej` and `pulp_wall`, each one primitive with indexed triangles (unsigned 32-bit indices).
- **Vertex attributes.** `POSITION` (float, mm), `NORMAL` (float, unit length, from the gradient of the design field that defines the interface; a vertex on the cervical line has a copy in each interface it belongs to, with that interface's normal) and `_DEPTH` (float, mm): the distance from the vertex to the nearest sample (a vertex or a triangle's centre) of another interface: from `enamel_surface` to `dej` (enamel thickness), from `root_surface` and from `dej` to `pulp_wall` (dentin thickness over the pulp), and from `pulp_wall` to `root_surface` (the dentin wall around the pulp).
- **Mesh extras.** `outer_tissue` and `inner_tissue`: the tissues on each side (air, enamel, dentin, pulp).
- **Materials.** One per interface, double-sided, metallic 0, with a base colour, a roughness (<!-- generated:gltf-roughness -->0.25 on the enamel surface, 0.7 elsewhere<!-- /generated:gltf-roughness -->) and an index of refraction from `KHR_materials_ior` (<!-- generated:gltf-ior -->1.631 enamel surface, 1.582 root surface, 1.540 junction, 1.39 pulp wall<!-- /generated:gltf-ior -->). There are no textures.
- **File extras** (`extras` at the top level): `name` (for example "Maxillary right central incisor"), `type_name` and `type_key`, `universal`, `fdi`, `arch` (`upper` or `lower`), `side` (`right` or `left`), `units` ("millimetre"), `frame`, `mesial_axis`, `level_of_detail` (`detail` or `display`), `voxel_mm`, `designed` (true), `note` (what the model is), `materials` (the cited material and optical block, as in `materials/materials.json`) and `modelled_relief_mm` (the relief the mesh itself carries).
- `asset.generator` is "ToothForm designed-tooth generator".

### STL files

Binary STL written by `tools/export_stl.py` from the glTF files: an 80-byte ASCII header naming the tooth, the facet count, and for each triangle a unit normal (computed from its corners), three corners in millimetres in the tooth's own frame (exactly the glTF positions) and a zero attribute. The default is the closed whole-tooth surface (`tooth_NN_display.stl`); `--tissues` writes `tooth_NN_<level>_enamel.stl`, `_dentin.stl` and `_pulp.stl`. Readers weld corners with identical coordinates; welded this way every edge is met by as many triangles running one way along it as the other, and the enclosed volume is positive. The STL release file carries the whole-tooth files at the display level. Files written by `tools/export_stl.py` from the display models in this repository match `SHA256SUMS`.

### `teeth/NN_<name>/tooth_NN.json`

| Field | Meaning |
|---|---|
| `name`, `type_name`, `type_key` | For example "Maxillary right central incisor", "Maxillary central incisor", `max_central` |
| `universal`, `fdi`, `palmer` | The tooth's number in the Universal (1–32), FDI (two digits: quadrant 1–4, place 1–8) and Palmer (quadrant letters UR, UL, LL, LR and place 1–8, typed as `UR1`) systems |
| `arch`, `side` | `upper` or `lower`; `right` or `left` (the patient's side) |
| `designed_as` | "right tooth", or "mirror image of the right tooth of the same type (#N)" |
| `mirror_of` | For a left tooth, the Universal number of the right tooth it mirrors; `null` for a right tooth |
| `mesial_axis` | `+X` or `-X` (see Units and frame) |
| `frame` | The frame, in words |
| `files` | `display` and `detail`: the file names of the two levels; `detail_location`: where the detail model is ("release archive": it is not in the repository) |
| `voxel_mm` | Grid spacing of each level (0.05 detail, 0.10 display) |
| `triangles` | Triangle counts of each solid (`enamel`, `dentin`, `pulp`, `surface` = whole tooth) at each level |
| `dimensions_mm` | Measured on the detail model: `crown_length` (from the buccal or labial cervical line; on molars to the buccal cusp tips), `root_length` (the longest root) and, for multi-rooted teeth, each root's length (`mesial_`, `distal_`, `mb_`, `db_`, `buccal_`, `palatal_root_length`), `overall_length`, `crown_md` and `crown_fl` (greatest crown widths, mesiodistal and faciolingual), `cervix_md` and `cervix_fl` (widths at the cervical line), `cej_curve_mesial` and `cej_curve_distal` (how far the cervical line curves towards the crown on each proximal side) |
| `volumes_mm3` | `enamel`, `dentin`, `pulp` and `tooth` volumes |
| `areas_mm2` | `enamel_surface` (outer enamel), `enamel_dentin_junction`, `root_surface` and `pulp_surface` areas |
| `form_designed` | The form designed for this type, in words |
| `form_chosen_where_teeth_vary` | Where real teeth vary: `form` (the one designed) and `why` (the prevalences behind the choice); `null` where the form is the usual one |
| `development_ages` | `first_calcification`, `crown_completed`, `eruption`, `root_completed` (typical ages as published) and `source_ids` |
| `anatomy` | `summary` (one sentence, with `summary_source_ids`; `null` where it had no published source), `morphology` (notes with `title`, `text` and `source_ids`) and `source_ids` (all sources of the notes) |
| `root_and_canals` | `summary`, `typical_canals`, `configurations` (published prevalences: `label`, `percentage`, `detail`, `source_ids`), `cautions` and `source_ids` |
| `design_record`, `plate`, `comparison`, `anatomy_sources` | Relative paths to the type's design record, plate, comparison table and the anatomy sources |
| `note` | What the tooth is: "Idealised tooth designed by this project's generator from textbook descriptions and published average dimensions: not a scan, not a specimen and not measured from any real tooth. Not reviewed by a dental anatomist, not validated and not a medical device." |

The source IDs of `development_ages`, `anatomy` and `root_and_canals` are those of `anatomy/sources.json`. Left and right teeth of a type share their dimensions, form and anatomy notes.

### `teeth/index.csv`

`universal`, `fdi`, `palmer`, `name`, `type_key`, `side`, `mirror_of` (blank for right teeth), `crown_length_mm`, `root_length_mm`, `crown_md_mm`, `crown_fl_mm`, `cervix_md_mm`, `cervix_fl_mm` (as in `tooth_NN.json`), `enamel_mm3`, `dentin_mm3`, `pulp_mm3` (rounded to 0.1), `surface_triangles_detail` (triangles of the whole-tooth surface at the detail level), `detail_glb_MB` and `display_glb_MB` (file sizes in megabytes, 10⁶ bytes).

### `designs/<type>/<type>_design.json`

| Field | Meaning |
|---|---|
| `type_key`, `name`, `type_name`, `family`, `arch`, `universal`, `universal_left`, `fdi`, `fdi_left`, `side`, `units`, `mesial_axis`, `left_tooth`, `generator` | Identity of the type, recorded for its right tooth |
| `detail`, `display` | For each level: `voxel_mm`; `interfaces` (vertices and triangles of each interface); `tissues` (for `enamel`, `dentin`, `pulp` and `surface`: vertices, triangles, `open_edges`, `overshared_edges` (edges met by more than two triangles), `area_mm2`, `volume_mm3`) |
| `measurements_mm` | Every measurement of the detail model (key names below) |
| `design_targets_mm` | The dimensions the design aimed at |
| `recorded` | The published values the type is compared with: `measurement`, `value`, `published_spread`, `source`, `note` |
| `materials`, `modelled_relief_mm` | The material block and the relief the mesh carries (as in `materials/materials.json`) |
| `cervical_line` | Points of the cervical line [x, y, z] in the right tooth's frame |
| `build_date`, `provenance` | `build_date` is the date of the build (YYYY-MM-DD). `provenance` holds `generator_sha256` (a hash over the generator sources that set the geometry and the measurements), `generator_files` (those files), `build_date`, `python` and `packages` (the versions that built it). `build_designed.py --measure-only` refuses a record whose hash is missing or differs from the current sources, unless `--force` is given |
| `landmarks` | Premolars and molars (empty in the records of the incisors and the canines), as designed: `cusps` (name → [x, y, z] of each tip) and, where the design has them, `fossa`, `chamber`, `furcation` (an [x, y] point each) and `pits` (a list of [x, y] points). These are in the generator's design frame (x towards mesial, y facial), not the right tooth's frame: for a lower tooth, negate x to place them on the right tooth |
| `foramina` | The apical foramina: for each canal that reaches one, the point [x, y, z] on the root's surface where it opens, in the right tooth's frame. The model carries a small dimple there, and the canal ends just under it |

**Measurement keys** follow a pattern. `md`, `fl` and `bl` are mesiodistal, faciolingual and buccolingual widths; `Nmm` is a level N mm below the cervical line, `Nmm_from_apex` or `Nmm_above_apex` N mm from a root's apex, `Nmm_below_furcation` N mm below a furcation; `cej`, `mid_root`, `apical_third` and `midway_to_4mm` (halfway from the cervical line to 4 mm from the apex) are levels on the root; `mb`, `ml`, `db`, `dl`, `b`, `l`, `p`, `d` name cusps, roots or canals (mesiobuccal, mesiolingual, distobuccal, distolingual, buccal, lingual, palatal, distal). Groups: crown and root sizes (`crown_*`, `root_*`, `*_root_length`, `overall_length`, `cervix_*`, `cej_*`); contours (`contact_*_height`, `facial_crest_*`, `lingual_crest_*`, `labial_surface_angle_deg`, `lingual_fossa_depth`, `*_marginal_ridge_height`); cusps (`cusp_height_*`, `intercusp_*_*`, `cusp_tip_*`, `central_fossa_*`, `occlusal_table_*`); enamel (`enamel_*`, `incisal_thickness_*`); volumes and areas (`*_volume_mm3`, `*_area_mm2`, `crown_dentin_pulp_volume_mm3`); pulp and canals (`pulp_*`, `chamber_*`, `floor_to_*_horn`, `pulp_horn_*`, `orifice_*_*`, `canal_*`, `canal_end_to_apex*`, `canal_length_*`); dentin walls (`wall_*`, `dentin_*`, `danger_zone_min_*`); furcations and roots (`furcation_below_*`, `root_trunk_*`, `*_root_*`, `root_divergence_*_deg`, `interapical_*`, `mesial_root_*concavity`); distances to the pulp from the cusp (`cusp_to_*`), from the midpoint between the cusp tips (`cuspmid_to_*`) or from the central fossa (`fossa_to_*`); and the Kvaal age-estimation ratios (`kvaal_*`). `literature/comparison/measurements_all.csv` gives every key a label in words.

### Field names of the first build

The design records in `designs/` and the glTF files in `teeth/` use the field names in the tables above. Files written by the build of 2026-11-18 (the first generation of the designs, kept in this repository's history and described in [`history/2026-11-18-build.md`](history/2026-11-18-build.md)) used older names, before the field names were unified; the tools read both.

| Where | Name in the first build | Name now |
|---|---|---|
| Design record and glTF `extras` | `key` | `type_key` |
| Design record and glTF `extras` | `tooth_type` | `type_name` |
| Each entry of `recorded` in a design record | `key`, `spread` | `measurement`, `published_spread` |
| Design record | (none) | `build_date`, `provenance` |
| glTF `extras` | `note`: "Idealised tooth generated from textbook form and average dimensions; not measured from any specimen." | `note`: the same text as in `tooth_NN.json` |

### `literature/`

| File | Columns or fields |
|---|---|
| `recorded_values.csv` | `type_key`, `measurement` (measurement key), `structure` (in words), `designed` (the design's value, blank if the model has no counterpart), `value` (the published value), `published_spread` (`SD x`, `IQR x`, `lo-hi` or blank), `source` (key in `sources.csv`), `compared_in` ("comparison table", "verification (dimension check)" or blank where the value is kept as context: a prevalence, another form of the tooth, or a measurement the model has no counterpart for), `note` (what was measured, how, on whom; "[published: …]" keeps a spread in the form it was published when it could not be used) |
| `sources.csv` | `source` (key), `citation` (as published; "(not read; quoted)" marks a source that was not read), `link` (DOI, PubMed or the publisher's page; blank for textbooks), `how_read` (in words, for example "abstract, read", "full text, read" or "textbook tables as reproduced in a secondary online excerpt, read"), `read_in_this_work` (`yes`; "secondary (values read as another work quotes or tabulates them)"; "no (quoted from another publication)"; or "no (seen only in a search-result summary)"), `kind` (one of: journal article, review article, textbook, book chapter, thesis, software, patent). A key is a short label, not a citation: a few keep the name they were given when the value was collected (for example `Wheeler2003` is the 1968 edition of Wheeler's textbook and `Collum2019` is Wang et al. 2019), and a few works are recorded under two keys because two searches found them |
| `form_facts.md` | Statements about the form of each type that the designs follow, in our own words, each with its source key |
| `comparison/<type>.md` | One table per type: structure, designed value, recorded value, published spread, source and verdict (below); then the other measurements, the recorded values with nothing measured against them, the mesh counts and the sources |
| `comparison/comparison_all.csv` | Every comparison row: `type_key`, `universal_right`, `measurement`, `structure`, `designed`, `recorded`, `published_spread`, `source`, `verdict` (below), `difference` (designed minus recorded), `note` |
| `comparison/measurements_all.csv` | Every measurement: `type_key`, `universal_right`, `measurement`, `structure` (in words), `value` |
| `comparison/summary.json` | `build_date` (the build the comparison describes); `generator_sha256` (the hash of the generator sources that built it, or a note that the build is older than that record); `types_compared`; `totals` (over all types: `comparisons`, `with_published_spread`, `inside`, `outside`, `matches`, `differs`); `repeated_rows` (`rule`: when a row repeats an earlier one; `rows`: how many do; `under_another_source_key` and `under_the_same_source_key`: how many of those the same work supplies under another key or the same key; `each_value_counted_once`: the totals again with each repeated value counted once); `verdicts` (each verdict with `verdict`, `counted_as` and `meaning`); `types` (per type: `type_key`, `type_name`, `build_date`, `comparisons`, `structures`, `inside`, `outside`, `matches`, `differs`, `measurements`); `outside_published_spread` (each row outside a published spread: `type_key`, `measurement`, `structure`, `designed`, `recorded`, `published_spread`, `source`, `note`) |
| `comparison/verification.json` | The verification pass of the build: `checks` (the names of the checks), `build_date`, `generator_sha256` (as in the summary; a list if the types were built by different sources) and `teeth`, per type: `type_key`, `type_name`, `notes` (what a check found to look at), a true or false result for each check (`dimensions`, `form`, `meshes`, `enamel`, `dentin`, `canals`, `mirror`, `materials`, `occlusal`) and the values behind them: `dimensions_checked`, `form_heights`, `overshared_edges_detail`, `enamel_min_occlusal_half`, `enamel_min_at`, `enamel_max`, `enamel_edge_taper` (the least thickness of the enamel for each millimetre from the cervical line, close to it), `dentin_min_pulp_to_root_surface`, `dentin_min_junction_to_pulp`, `canal_end_to_apex`, `canal_series_checked`, `canal_largest_reversal`, `volumes_mm3`, `occlusal_relief_mm` (premolars and molars only) and `relief_mm` |

In `verification.json`, `form_heights` gives for each contact area and crest of curvature its height in mm, its share of the crown's height and the third of the crown expected; `occlusal_relief_mm` gives the rms, 95th percentile and deepest fine relief of the occlusal table, the table's area and its rms against the mandibular first molar's; `relief_mm` gives the rms and largest seeded irregularity on the root surface, the crown walls, the occlusal or incisal part and the junction (the growth lines and the unevenness of the cervical line are not counted; the pulp wall has none). When `verify_designed.py` is run on the repository (`--dataset`) it adds a further check, checksums, which compares the model files with `SHA256SUMS`; the file kept here comes from the run over the build and does not include it.

**Verdicts.** Each comparison row gets one verdict. A row with a published spread counts as inside or outside it; a row without one counts as a match or a difference.

| Verdict | Meaning | Counted as |
|---|---|---|
| within 1 SD | Within one standard deviation of the recorded mean | inside |
| within 2 SD | Within two standard deviations, but not one | inside |
| outside 2 SD | More than two standard deviations from the recorded mean | outside |
| within half an interquartile range | Within half the interquartile range of the recorded value (usually a median) | inside |
| within one interquartile range | Within one interquartile range, but not half of one | inside |
| outside one interquartile range | More than one interquartile range from the recorded value | outside |
| inside the range | Inside the published range (lowest to highest) | inside |
| outside the range | Outside the published range | outside |
| within 0.15 mm or 5% | No published spread: within 0.15 mm or 5% of the recorded value, whichever is larger | match |
| beyond 0.15 mm and 5% | No published spread: further from the recorded value than that | differ |

`summary.json` lists the same verdicts with what each counts as.

### `materials/`

- `materials.json`: `note`; `materials` (for `enamel`, `dentin`, `cementum`, `pulp` and `whole_tooth`: optical, surface, structural and physical properties, each with its value, spread or note and source; the pulp's optical entries are assumptions and say so); `relief_carried_by_the_mesh_mm` (per type: the depth of the growth lines on the detail model's enamel; under `all`: their spacing, the size of the surfaces' slight unevenness, and a note).
- `material_sources.csv`: the full citation of every work the material block names, one row per work and property: `property` (its place in the block, for example `enamel/optical/refractive_index`), `source_as_given` (the short form in the block), `work`, `citation`, `link` and `how_read`. The block itself is written into every model file and is kept exactly as built.
- `material_literature.csv`: further recorded properties of the tissues: `tissue`, `property`, `type_key` (if specific), `value`, `unit`, `published_spread`, `source` (key in `literature/sources.csv`), `note`. They are not embedded in the model files.

### `anatomy/`

Anatomy notes compiled for the ToothForm app and cleaned for this dataset, as data. Left and right teeth share a type.

- `tooth_classes.json`: `note` and `tooth_classes`, one per type, with `class_id`, `type_key` and the `development_ages`, `anatomy` and `root_and_canals` blocks described under `tooth_NN.json`.
- `glossary.json`: `note` and `terms`, each with `term`, `aliases` (other forms of the word), `definition` and `source_ids`.
- `dimensions.json`: `note` (what each column is), `unit` ("mm"), `source_ids` (the entries in `sources.json` of the two tables, under `wheeler` and `woelfel`) and `teeth`: per type, `type_key`, `universal`, `universal_left` and `rows` of `id` (measurement key), `label`, `model` (the designed tooth, rounded to 0.1 mm; `make_library.py` rewrites this column from each build), `wheeler` (Wheeler's dimension suggested for carving, not a measured mean), `woelfel` and `woelfel_range` (Woelfel's average and range of extracted teeth). A published value appears only where it was read in the textbook's own table, not where another work quotes it; several of those tables were read as reproduced in a secondary online copy, and `how_read` in `literature/sources.csv` says which.
- `sources.json`: `note` and `sources`, each with `id`, `title`, `authors`, `year`, `locator` (edition, chapter, pages or table, and what the source was used for), `kind` (free text here, for example "Textbook reference", "journal article" or "Systematic review"; not the controlled list of `literature/sources.csv`) and, except for textbooks, `link`. Sources that the literature records also use (their IDs are the keys of `literature/sources.csv`) give the full citation in `title`, leave `authors`, `year` and `locator` empty and say how they were read in `how_read`.
- Each note is cited individually. The app the notes were compiled for listed its sources per tooth type; for this dataset each note and summary was checked against the published sources (the textbooks' recorded form facts, the university e-learning module's transcript, the journal studies and the scope of the cited textbook chapters), and the notes and summaries that only unpublished course or lecture notes supported were left out.

### `generator/research/*.json`

The literature records the generator loads (`references.py`), one file per search: `anterior`, `premolars`, `maxillary_molars`, `mandibular_molars_and_all`, `woelfel_tables`, `wheeler_tables` (November 2026) and `molar_pulp_root`, `anterior_premolar_pulp_root`, `crown_form`, `edj_enamel` (December 2026). Each has `sources` (key → `citation`, `link`, `how`, `read`, `kind`, with the same list of kinds as `literature/sources.csv`) and `teeth` (type key, or `all`, → `dimensions`: `key`, `value`, `spread`, `source`, `note` and sometimes `tooth`; `morphology`: `fact`, `source`; `materials`: `tissue`, `property`, `value`, `unit`, `spread`, `source`, `note`, sometimes `tooth`), and some keep notes on the search and on gaps in the literature (`meta`, `_about`, `gaps`, `gaps_and_conflicts`). A value from a textbook is kept only where a design is set against it.

### `SHA256SUMS`

One line per model file, `<sha256>  <path>`, for the display and detail glTF files and the whole-tooth STL files of all 32 teeth of the build described here. The detail and STL files are not in the repository; they are published as release files. Check the files you have with `shasum -a 256 -c --ignore-missing SHA256SUMS` (on Linux, `sha256sum -c --ignore-missing SHA256SUMS`; on Windows, see the README).
