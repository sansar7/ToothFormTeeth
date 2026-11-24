# The generator

The Python source that designs, builds, measures, compares and checks the sixteen tooth types, and assembles the published dataset. Nothing here reads a scan. The design record, the comparison with the literature and the limits are in [`docs/METHODS.md`](../docs/METHODS.md); the file formats are in [`docs/DATA.md`](../docs/DATA.md).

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

Use Python 3.9 to 3.12 with the pinned packages (the published teeth were built with CPython 3.9.6 on macOS, Apple silicon; newer Pythons cannot install these versions). Keep build folders and the environment outside cloud-synced folders; a full build writes about 830 MB.

```sh
python3.9 -m venv /tmp/toothform-venv
/tmp/toothform-venv/bin/python -m pip install -r requirements.txt
```

Run the commands below from the repository folder with that Python. `-B` keeps `__pycache__` folders out of the repository.

## Run

```sh
python -B generator/build_designed.py --out /tmp/toothform-build                    # all sixteen types, both sides, at 0.05 and 0.10 mm (about an hour and a half on one Apple-silicon Mac)
python -B generator/build_designed.py man_central --out /tmp/toothform-build        # chosen types (the mandibular central incisor takes under a minute)
python -B generator/build_designed.py max_m1 --detail 0.08 --display 0.2 --out /tmp/try   # coarser and faster (not the published settings)
python -B generator/build_designed.py --measure-only --out /tmp/toothform-build     # refresh the measurements without re-exporting
python -B generator/build_designed.py --records-only --out /tmp/toothform-build     # refresh the recorded values in each design record, building nothing
python -B generator/report_table.py --src /tmp/toothform-build --doc docs/METHODS.md   # comparison tables, and the summary in docs/METHODS.md
python -B generator/verify_designed.py --src /tmp/toothform-build --relief            # verification pass over a build (below)
python -B generator/verify_designed.py --dataset . --detail /tmp/unpacked-detail      # the same checks on the published files
python -B generator/make_library.py . --src /tmp/toothform-build                      # assemble the dataset (teeth/, designs/, literature/, materials/)
python -B generator/measure.py max_m1 0.1               # print every measurement of a quick build
python -B generator/check_tissues.py 0.1                # enamel, dentin and pulp each one connected piece
python -B generator/overview.py designs overview.png    # one sheet of all sixteen types, from the plates
python -B generator/preview.py man_pm1 0.1 /tmp/man_pm1.png          # quick sheet while editing a design
python -B generator/preview.py man_pm1 0.08 /tmp/crown.png crown     # occlusal close-up with contour lines
```

The published settings are 0.05 mm (detail) and 0.10 mm (display). A molar at 0.05 mm needs about 6 GB of memory. The seeds of the natural irregularity are fixed, so a rebuild with the pinned packages gives the same files byte for byte; this was confirmed for the mandibular central incisor (#25 and #24) in a fresh environment. Other platforms or package builds may differ in the last bits of floating-point results; that has not been tested.

Tools for the published files are in [`tools/`](../tools/): `export_stl.py` writes STL files and `make_release.py` builds the release archives.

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

Edit the control points or feature amplitudes in the tooth's module, run `preview.py` at 0.1 mm (a few seconds) and `measure.py`, read the numbers against the targets, then rebuild. The frame is abstract (mesial, facial, occlusal); `export.py` turns it into a right- or left-handed tooth. A changed tooth is a new design: rebuild it at the published settings, rerun the tables, the verification pass and `make_library.py`, then rewrite `SHA256SUMS` with `tools/make_release.py --write-checksums`.

These are idealised forms built to published averages. They are not measured from any specimen and have not been reviewed by a dental anatomist.
