# The generator

The Python source that designs, builds, measures, compares and checks the sixteen tooth types, and assembles the dataset. Nothing here reads a scan. The design record, the comparison with the literature and the limits are in [`docs/METHODS.md`](../docs/METHODS.md); the file formats are in [`docs/DATA.md`](../docs/DATA.md).

Every type is designed as a right tooth with enamel, dentin and pulp; the left tooth is its mirror image. This is the third generation of the generator (22 December 2026): the shape kernel, the mesher and all sixteen designs are new.

| Part | Module |
|---|---|
| The sixteen designs, one module each | `design_max_central.py` (#8), `design_max_lateral.py` (#7), `design_max_canine.py` (#6), `design_max_pm1.py` (#5), `design_max_pm2.py` (#4), `design_max_m1.py` (#3), `design_max_m2.py` (#2), `design_max_m3.py` (#1), `design_man_central.py` (#25), `design_man_lateral.py` (#26), `design_man_canine.py` (#27), `design_man_pm1.py` (#28), `design_man_pm2.py` (#29), `design_man_m1.py` (#30), `design_man_m2.py` (#31), `design_man_m3.py` (#32) |
| Shapes: lofted outlines, sheets, grooves, canals, natural irregularity | `geom.py` |
| Occlusal tables: cusps, ridges and the grooves between them, and the dentin beneath | `occlusal.py` |
| A tooth put together from its parts | `anatomy.py` |
| Meshes: surfaces from fields, cut and joined along the cervical line | `surface.py`, `multimesh.py`, `export.py` |
| Measurements, recorded values, comparison, checks | `measure.py`, `references.py`, `report_table.py`, `verify_designed.py`, `check_tissues.py` |
| Pictures | `render.py`, `preview.py`, `overview.py` |
| Material data; the dataset and its documents | `materials.py`, `make_library.py`, `update_docs.py` |

`teeth.py` lists the sixteen types (keys such as `max_central`, `man_m2`) with their Universal and FDI numbers and builds one. `forms.py` holds the form designed for each type and, where teeth vary, the form chosen and why.

## Setting up

Use Python 3.9, 3.10, 3.11 or 3.12 with the pinned packages (NumPy, SciPy and Pillow); newer versions cannot install them. The files in this repository were built with CPython 3.9.6 on macOS (Apple silicon), the version of the `/usr/bin/python3` that macOS includes. Keep build folders and the environment outside the repository and outside cloud-synced folders; a full build writes several hundred megabytes.

```sh
python3 --version
python3 -m venv /tmp/toothform-venv
/tmp/toothform-venv/bin/python -m pip install -r requirements.txt
```

On Windows use `py -3.12 -m venv` (or the version you have) and the environment's `Scripts\python.exe`; Windows has not been tested. A full build was tested on Linux (x86-64, CPython 3.12.3); [the README](../README.md#rebuilding-with-the-generator) says how its files compare with the ones here. Run the commands below from the repository folder with that Python. `-B` keeps `__pycache__` folders out of the repository. Every script prints its options with `--help`.

**Fonts.** The plates (`build_designed.py`, `preview.py`) and the overview picture (`make_library.py`, `overview.py`) are lettered in Helvetica on macOS. Elsewhere, name a TrueType font with `--font`, for example `--font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` on Linux or `--font C:\Windows\Fonts\arial.ttf` on Windows. The pictures then differ from the ones here in their lettering, and the test that redraws the overview, which needs Pillow and Helvetica, is skipped.

## The full refresh

After any change to a design, rebuild and reassemble everything, in this order. `B` is a build folder outside the repository.

```sh
B=/tmp/toothform-build
python -B generator/build_designed.py --out $B --jobs 3
python -B generator/report_table.py --src $B
python -B generator/verify_designed.py --src $B --relief
python -B generator/make_library.py . --src $B
python -B generator/update_docs.py --dataset .
python -B tools/make_release.py --build $B --write-checksums
python -B -m unittest discover -s tests
python -B tools/make_release.py --build $B --out /tmp/toothform-dist --version <version>   # only when releasing
```

1. **`build_designed.py`** builds all sixteen types at 0.05 mm (detail) and 0.10 mm (display), both sides, with their design records and plates, in about four minutes with `--jobs 3`; a molar needs about 3 GB of memory. `--out` is required and must be outside the repository. `--jobs N` builds N types at a time. `--date YYYY-MM-DD` sets the build date recorded (default `SOURCE_DATE_EPOCH`, else today); `--font` as above. Name type keys (for example `man_central`) to build only those, and use `--detail` and `--display` to try coarser grids while designing; `make_library.py` assembles only a build of all sixteen types, and the dataset uses 0.05 and 0.10 mm. Each design record carries the build date and the provenance: a hash of the generator sources that set the geometry and the measurements.
2. **`report_table.py`** sets every recorded value beside the measured one and writes the comparison tables, the CSV files and `summary.json` into `$B/comparison/`. `--src` is required; it writes nothing unless every design record is present. `--types` gives a partial set for a look while designing. The build date in the tables is the one in the design records.
3. **`verify_designed.py`** checks dimensions, form, meshes, enamel and dentin thickness, canals, mirror pairs, materials and occlusal relief, and writes `$B/comparison/verification.json`; `--relief` (half a minute) also measures the seeded irregularity, which `make_library.py` requires. It exits 1 if a check fails. The same checks run on the repository with `--dataset .` (adding a check of `SHA256SUMS`; `--json <file>` keeps the result). It needs the detail models, which are not in the repository: unpack the detail release archive into the tooth folders, or give the folder it was unpacked into with `--detail <folder>`.
4. **`make_library.py`** assembles the dataset in the repository: `teeth/`, `designs/`, `literature/`, `materials/`, the `model` column of `anatomy/dimensions.json` and `overview_16_types.png`. It refuses an incomplete or inconsistent build (a design record, comparison table or verification missing or from another build, recorded values or a material block other than `references.py` and `materials.py` give today, a failed check, or types built by different generator sources) and then writes nothing. It removes only files at the exact paths it writes, never through a symbolic link, and lists anything else it finds in those folders as left in place. It also refuses a build whose recorded sources differ from the ones here unless you pass `--allow-source-mismatch`. `--with-detail` copies the detail models into the tooth folders.
5. **`update_docs.py`** rewrites the generated blocks of every tracked Markdown file outside `docs/history/` (the parts between `<!-- generated:NAME -->` and `<!-- /generated:NAME -->`) from the new data. `--list` prints the blocks; `--check` writes nothing and fails if a block is out of date, a marker names an unknown block or is not written exactly so. The tests run the check.
6. **`make_release.py --write-checksums`** rewrites `SHA256SUMS` from the build and the repository, writing no archive.
7. **The tests** check that every file agrees with the design records and the generator's sources, that the documents are current and that every field is documented.
8. **`make_release.py --out`** builds the two release archives, only when releasing. It needs a version, from `CITATION.cff` or `--version`. It refuses a build whose display models differ from the repository's, and checks every file against `SHA256SUMS` before and after packing.

Then read the plates and the documents' hand-written text again: the blocks change by themselves, but a sentence about a design does not.

## Other commands

```sh
python -B generator/build_designed.py --measure-only --out $B     # refresh the measurements and recorded values, keeping the models
python -B generator/build_designed.py --records-only --out $B     # refresh only the recorded values, material block and modelled relief
python -B generator/measure.py max_m1 0.1                          # print every measurement of a quick build
python -B generator/check_tissues.py 0.1 max_m1                    # enamel, dentin and pulp each one connected piece
python -B generator/overview.py designs /tmp/overview.png          # one sheet of all sixteen types, from the plates
python -B generator/preview.py man_pm1 /tmp/man_pm1.png            # plate of a quick build, and what lies outside a published spread
python -B generator/preview.py man_pm1 /tmp/man_pm1.png --voxel 0.05 --all   # at the grid of the models, with every comparison
```

`--measure-only` and `--records-only` keep the models of an earlier build, so they are guarded. `--measure-only` is refused unless the current generator sources built the records it refreshes; records built before provenance was recorded (the build of 2026-11-18) are refused unless you pass `--force`. `--records-only` touches no geometry; it prints a warning in the same cases and goes on. `preview.py` and `overview.py` need an output path.

Tools for the dataset's files are in [`tools/`](../tools/): `export_stl.py` writes STL files and `make_release.py` builds the release archives and `SHA256SUMS`.

## How a tooth is made

Everything is a smooth implicit surface in an anatomical frame (x mesial, y facial, z occlusal, millimetres, z = 0 at the facial cervical line). A design module lists the parts of one tooth; `anatomy.py` puts them together.

1. **Outlines** (`geom.Loft`). The crown's walls, the roots, the chamber and the canals are closed outlines around an axis that change with height. The mesial, distal, facial and lingual profiles are smooth curves through control points, as drawn in the standard views of a dental anatomy atlas, and each quarter of the section has its own roundness. The control points are the design; they are set from textbook descriptions and published dimensions.
2. **Wall anatomy** (`geom.side`, `furrow`, `spot`, `tubercle`): labial hollows and lobes, developmental grooves that run onto the walls, the cusp of Carabelli, root depressions.
3. **Occlusal tables** (`occlusal.Table`). Every cusp is a mound carried by its own ridges: the triangular ridge, the mesial and distal arms of the crest line and accessory ridges, each convex across. Neighbouring mounds meet in narrow creases, and those creases are the developmental grooves, as on enamel that grew outwards from separate cusps. Between the ridges of one cusp run shallower supplemental grooves that fade as they climb. Pits, and shallower stretches where a ridge crosses a groove, are set by hand. The drawn lines wander by about a tenth of a millimetre, from a fixed seed.
4. **Lingual surfaces and incisal edges** of the front teeth (`geom.Sheet`, `geom.Plane`): a thin-plate surface through the cingulum, the marginal ridges and the fossa; an edge with faint mamelons.
5. **Enamel and dentin.** Under the walls the junction lies inside the outer surface by a thickness that is nothing at the cervical line and grows towards the cusps. Under an occlusal table the dentin has the same cusps and ridges as the enamel, lower, sharper and steeper, each cusp with its own thickness at the tip and at the foot of its ridges, and a smooth basin where the enamel has grooves.
6. **Roots.** The roots of a multi-rooted tooth are separate lofts joined by a rounded fork; the body's outline carries on as the root trunk until they take over. Third molars have one fused root body with a groove for each line of fusion.
7. **Pulp** (`anatomy.Pulp`): a chamber between a roof with horns under the cusps and a floor drawn between the canal orifices, and one tapering canal per orifice, oval where published sections are oval, whose outline takes up the form of the root around it (`anatomy._follow`): turned with it, narrower beside a thin wall, bent round a hollow. A canal narrows to its constriction, widens a little and ends just under a dimple on the root's surface, the foramen, a little to the side of the tip. The pulp never comes closer to the outside than a set film of dentin.
8. **Natural irregularity.** The outer surface undulates by about a hundredth of a millimetre (`geom.Ripple`), the cervical line by about 0.02 mm (`geom.Wander`), and the enamel of the walls carries faint growth lines in its cervical part, at the measured depth, drawn further apart than real ones so that the detail mesh can hold them (`geom.GrowthLines`). The junction and the pulp wall are smooth.
9. **Meshes** (`surface.py`). Each field is sampled on the grid and turned into a closed, manifold surface by dual marching cubes; the vertices are spread evenly and moved onto the exact field. The enamel surface, the root surface and the junction are then cut along the cervical line and joined to one shared line of vertices, so the tissues meet there without a gap or a step. `multimesh.py` holds the four interfaces (`enamel_surface`, `root_surface`, `dej` and `pulp_wall`); `export.py` writes the glTF files.

## Checked against the literature

- `measure.py` measures the built tooth (not the design numbers): crown and root dimensions, the cervical line, cusp tips and their spacing, enamel thickness at set points, tissue volumes and areas, root and canal sections, dentin walls, the pulp chamber, horns, orifices, furcation levels, root trunks and root divergence.
- `references.py` holds the recorded values, each with its published spread, source and what was measured. The first three types' values are written in the file; the rest are loaded from `research/*.json`, the literature-search records, cleaned for publication (see `docs/METHODS.md`). Each source says how it was read and whether it was read or only quoted. `report_table.py` sets recorded and designed values side by side.
- `materials.py` holds the recorded texture and material properties of enamel, dentin, cementum and pulp (refractive index, scattering, absorption, roughness, perikymata, junction scallops, colour) with sources, and what relief each tooth's mesh carries. Both are written into each design record and each glTF file's `extras`.

## Verification pass

`verify_designed.py` reads the finished files back and checks every tooth type: the table dimensions lie between Wheeler's and Woelfel's values; contact areas and crests of curvature sit in their textbook thirds; every tissue mesh is closed and each interface is one connected piece (so every canal reaches its chamber); the enamel has no thin spot and the pulp keeps its distance from the root surface and the enamel; each canal ends short of its apex and tapers steadily; the left tooth is the exact mirror of the right; the material block is attached; and the fine relief of each premolar's and molar's occlusal table is set beside the mandibular first molar's. With `--relief` it also builds each type with and without its seeded irregularity and measures the difference on each layer. The limits are working rules of the script, not published standards, and passing them is engineering evidence only.

The pictures still need a person: the numeric checks cannot judge whether a form reads as the right tooth. One trap when reading plates: the long sections are drawn along curved paths that follow the canals, and a path that leaves the chamber before it reaches a canal draws a spur of dentin that is not in the tooth. Check a doubtful detail with a straight slice before changing a design.

## Files written per tooth type

| File | Contents |
|---|---|
| `tooth_NN_detail.glb`, `tooth_NN_display.glb` | glTF 2.0 binary for the right tooth and for its left mirror (NN = Universal number), one mesh per interface, at 0.05 mm and 0.10 mm |
| `<type>_design.json` | Measurements, design targets, the recorded values they are compared with, the material properties, mesh counts and closure checks, landmarks and the cervical line as points |
| `<type>_plate.png` | Five views, close-ups (an occlusal contour map for cusped teeth), layered views, the dentin alone, and sections drawn along the canals |
| `comparison/` (from `report_table.py`) | One comparison table per type, all rows as CSV, every measurement as CSV, and a summary |

## Changing a design

1. Edit the control points, ridges or thicknesses in the type's module, `design_<key>.py`. The frame is abstract (mesial, facial, occlusal); `export.py` turns it into a right- or left-handed tooth.
2. Look at it: `preview.py <key> <file>.png` takes some seconds, draws the plate and prints the measurements that lie outside a published spread. `measure.py <key>` prints every measurement, and `check_tissues.py 0.1 <key>` checks that each tissue is one piece.
3. Repeat until the numbers and the pictures are right. Check a doubtful detail in a section with a straight slice before changing a design.
4. A changed tooth is a new design. A change to any geometry source changes the provenance hash, so every type must be rebuilt in one build: `make_library.py` refuses types built by different sources, and `--measure-only` refuses records the current sources did not build. Run the full refresh above, from `build_designed.py` to passing tests.
5. Update the hand-written text that the change makes wrong (the forms in `forms.py`, METHODS, the anatomy notes), and add a dated file to `docs/history/` if the build is worth recording.

These are idealised forms built to published averages. They are not measured from any specimen, have not been reviewed by a dental anatomist and are not validated.
