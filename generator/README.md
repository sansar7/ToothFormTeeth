# The generator

The Python source that designs, builds, measures, compares and checks the sixteen tooth types, and assembles the dataset. Nothing here reads a scan. The design record, the comparison with the literature and the limits are in [`docs/METHODS.md`](../docs/METHODS.md); the file formats are in [`docs/DATA.md`](../docs/DATA.md).

Every type is designed as a right tooth with enamel, dentin and pulp; the left tooth is its mirror image.

| Types | Module |
|---|---|
| Maxillary central incisor (#8) | `design_incisor.py` |
| Maxillary lateral incisor (#7), mandibular central (#25) and lateral (#26) incisors | `design_incisors.py` |
| Maxillary canine (#6) | `design_canine.py` |
| Mandibular canine (#27) | `design_man_canine.py` |
| Premolars (#5, #4, #28, #29) | `design_premolar.py` |
| Mandibular first molar (#30) | `design_molar.py` |
| Maxillary molars (#3, #2, #1), mandibular second and third molars (#31, #32) | `design_molars.py` with the numbers in `specs_molars.py` |

`teeth.py` lists the sixteen types (keys such as `max_central`, `man_m2`), their Universal and FDI numbers and how each is built. `forms.py` holds the form designed for each type and, where teeth vary, the form chosen and why.

## Setting up

Use Python 3.9, 3.10, 3.11 or 3.12 with the pinned packages; newer versions cannot install them. The build of 2026-11-18 used CPython 3.9.6 on macOS (Apple silicon), the version of the `/usr/bin/python3` that macOS includes. Keep build folders and the environment outside the repository and outside cloud-synced folders; a full build writes several hundred megabytes.

```sh
python3 --version
python3 -m venv /tmp/toothform-venv
/tmp/toothform-venv/bin/python -m pip install -r requirements.txt
```

On Windows use `py -3.12 -m venv` (or the version you have) and the environment's `Scripts\python.exe`; Windows and Linux have not been tested. Run the commands below from the repository folder with that Python. `-B` keeps `__pycache__` folders out of the repository. Every script prints its options with `--help`.

**Fonts.** The plates (`build_designed.py`, `preview.py`) and the overview picture (`make_library.py`, `overview.py`) are lettered in Helvetica on macOS. Elsewhere, name a TrueType font with `--font`, for example `--font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` on Linux or `--font C:\Windows\Fonts\arial.ttf` on Windows. The pictures then differ from the ones here in their lettering, and the test that redraws the overview, which needs Pillow and Helvetica, is skipped.

## The full refresh

After any change to a design, rebuild and reassemble everything, in this order. `B` is a build folder outside the repository.

```sh
B=/tmp/toothform-build
python -B generator/build_designed.py --out $B
python -B generator/report_table.py --src $B
python -B generator/verify_designed.py --src $B --relief
python -B generator/make_library.py . --src $B
python -B generator/update_docs.py --dataset .
python -B tools/make_release.py --build $B --write-checksums
python -B -m unittest discover -s tests
python -B tools/make_release.py --build $B --out /tmp/toothform-dist --version <version>   # only when releasing
```

1. **`build_designed.py`** builds all sixteen types at 0.05 mm (detail) and 0.10 mm (display), both sides, with their design records and plates, in about an hour and a half; a molar needs about 6 GB of memory. `--out` is required and must be outside the repository. `--date YYYY-MM-DD` sets the build date recorded (default `SOURCE_DATE_EPOCH`, else today); `--font` as above. Name type keys (for example `man_central`, about a minute) to build only those, and use `--detail` and `--display` to try coarser grids while designing; `make_library.py` assembles only a build of all sixteen types, and the dataset uses 0.05 and 0.10 mm. Each design record carries the build date and the provenance: a hash of the generator sources that set the geometry and the measurements.
2. **`report_table.py`** sets every recorded value beside the measured one and writes the comparison tables, the CSV files and `summary.json` into `$B/comparison/`. `--src` is required; it writes nothing unless every design record is present. `--types` gives a partial set for a look while designing. The build date in the tables is the one in the design records.
3. **`verify_designed.py`** checks dimensions, form, meshes, enamel and dentin thickness, canals, mirror pairs, materials and occlusal relief, and writes `$B/comparison/verification.json`; `--relief` (about four and a half minutes) also measures the seeded irregularity, which `make_library.py` requires. It exits 1 if a check fails. The same checks run on the repository with `--dataset .` (adding a check of `SHA256SUMS`; `--json <file>` keeps the result). It needs the detail models, which are not in the repository: unpack the detail release archive into the tooth folders, or give the folder it was unpacked into with `--detail <folder>`.
4. **`make_library.py`** assembles the dataset in the repository: `teeth/`, `designs/`, `literature/`, `materials/`, the `model` column of `anatomy/dimensions.json` and `overview_16_types.png`. It refuses an incomplete or inconsistent build (a design record, comparison table or verification missing or from another build, recorded values or a material block other than `references.py` and `materials.py` give today, a failed check, or types built by different generator sources) and then writes nothing. It removes only files at the exact paths it writes, never through a symbolic link, and lists anything else it finds in those folders as left in place. It also refuses a build whose recorded sources differ from the ones here unless you pass `--allow-source-mismatch`. `--with-detail` copies the detail models into the tooth folders.
5. **`update_docs.py`** rewrites the generated blocks of every tracked Markdown file outside `docs/history/` (the parts between `<!-- generated:NAME -->` and `<!-- /generated:NAME -->`) from the new data. `--list` prints the blocks; `--check` writes nothing and fails if a block is out of date, a marker names an unknown block or is not written exactly so. The tests run the check.
6. **`make_release.py --write-checksums`** rewrites `SHA256SUMS` from the build and the repository, writing no archive.
7. **The tests** check that every file agrees with the design records and the generator's sources, that the documents are current and that every field is documented.
8. **`make_release.py --out`** builds the two release archives, only when releasing. It needs a version, from `CITATION.cff` or `--version` (`CITATION.cff` has none yet). It refuses a build whose display models differ from the repository's, and checks every file against `SHA256SUMS` before and after packing.

Then read the plates and the documents' hand-written text again: the blocks change by themselves, but a sentence about a design does not.

## Other commands

```sh
python -B generator/build_designed.py --measure-only --out $B     # refresh the measurements and recorded values, keeping the models
python -B generator/build_designed.py --records-only --out $B     # refresh only the recorded values, material block and modelled relief
python -B generator/measure.py max_m1 0.1                          # print every measurement of a quick build
python -B generator/check_tissues.py 0.1 max_m1                    # enamel, dentin and pulp each one connected piece
python -B generator/overview.py designs /tmp/overview.png          # one sheet of all sixteen types, from the plates
python -B generator/preview.py man_pm1 0.1 /tmp/man_pm1.png        # quick sheet while editing a design
python -B generator/preview.py man_pm1 0.08 /tmp/crown.png crown   # occlusal close-up with contour lines
```

`--measure-only` and `--records-only` keep the models of an earlier build, so they are guarded. `--measure-only` is refused unless the current generator sources built the records it refreshes; the records of 2026-11-18 have no provenance, so it is refused on them unless you pass `--force`. `--records-only` touches no geometry; it prints a warning in the same cases and goes on. `preview.py` and `overview.py` need an output path.

Tools for the dataset's files are in [`tools/`](../tools/): `export_stl.py` writes STL files and `make_release.py` builds the release archives and `SHA256SUMS`.

## How a tooth is made

1. **Fields on a grid** (`toothgen.py`). The tooth is designed in an anatomical frame (x mesial, y facial, z occlusal, millimetres, z = 0 at the facial cervical line) as signed-distance-like fields sampled every 0.05 mm.
2. **Lofted outlines.** A body is a stack of cross-sections whose mesial, distal, facial and lingual outlines are smooth curves through control points, as drawn in the five standard views of a dental anatomy atlas. Each cross-section is a superellipse with its own roundness at each line angle. The control points are the design; they are set from textbook descriptions and dimensions.
3. **Surface anatomy** is added as displacements in millimetres: lingual fossae and marginal ridges, labial lobes, root depressions. Cusped teeth (`kit.py`) get an occlusal table of cusp mounds and ridges that meet in valleys, with fissures, pits and supplemental grooves cut in.
4. **Roots of multi-rooted teeth.** The crown's walls run down as the root trunk and morph into separate root lofts. A designed furcation roof closes the space between the roots, so each furcation entrance sits at a chosen distance from the cervical line. Third molars have no furcation: their walls taper on as one fused root body.
5. **Tissues.** The enamel–dentin junction is the surface offset inwards by a thickness map that falls to nothing at the cervical line. The pulp is designed separately (chamber, horns, one canal per orifice) and kept a minimum distance inside the dentin.
6. **Natural relief** (`surface_texture`, `tissues`). Seeded smooth noise adds a faint unevenness to every layer, a finer matte roughness to the root, faint perikymata to the cervical enamel, fine scalloping to the junction and a slightly lumpy pulp wall.
7. **Meshes** (`multimesh.py`). Every voxel is air, enamel, dentin or pulp, and one surface-nets pass meshes all four interfaces at once, so the tissues share their boundaries exactly: `enamel_surface`, `root_surface`, `dej` and `pulp_wall`. Vertices are then moved onto the exact surface of the field that defines them. `export.py` writes the glTF files.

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

1. Edit the control points or feature amplitudes in the type's module (for the molars built by `design_molars.py`, the numbers are in `specs_molars.py`). The frame is abstract (mesial, facial, occlusal); `export.py` turns it into a right- or left-handed tooth.
2. Look at it: `preview.py <key> 0.1 <file>.png` takes a few seconds and prints the main dimensions against the design targets; add `crown` for the occlusal close-up. `measure.py <key>` prints every measurement, and `check_tissues.py 0.1 <key>` checks that each tissue is one piece.
3. Repeat until the numbers and the pictures are right. Check a doubtful detail in a section with a straight slice before changing a design.
4. A changed tooth is a new design. A change to any geometry source changes the provenance hash, so every type must be rebuilt in one build: `make_library.py` refuses types built by different sources, and `--measure-only` refuses records the current sources did not build. Run the full refresh above, from `build_designed.py` to passing tests.
5. Update the hand-written text that the change makes wrong (the forms in `forms.py`, METHODS, the anatomy notes), and add a dated file to `docs/history/` if the build is worth recording.

These are idealised forms built to published averages. They are not measured from any specimen, have not been reviewed by a dental anatomist and are not validated.
