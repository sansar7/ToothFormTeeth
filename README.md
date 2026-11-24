# ToothForm Designed Teeth

Thirty-two permanent teeth for dental students, teachers and researchers: 3D models with enamel, dentin and pulp, every measurement of each model, how it compares with published values, and the sources. Source-available, free for noncommercial use.

![The sixteen tooth types: buccal view, occlusal view and faciolingual section of each](overview_16_types.png)

> **Disclaimer.** These are educational models. They were **designed**, not scanned or measured from real teeth. They have **not been reviewed by a dental anatomist** and are **not validated**. They are **not a medical device** and must not be used for diagnosis, treatment planning, or making restorations, guides or appliances for patients. They come with **no warranty** of any kind. Check anything that matters against authoritative references.

## What these teeth are

- **Designed, not scanned.** Each of the sixteen tooth types of the permanent dentition was designed once, by a computer program (the generator in `generator/`), as a right tooth with enamel, dentin and pulp. The design follows textbook descriptions of the tooth's form and published average dimensions. No real tooth was scanned, measured or copied.
- **Left teeth are mirror images.** Each left tooth is the exact mirror image of the right tooth of the same type, giving 32 teeth. A real mouth is not perfectly symmetrical.
- **Idealised.** Each model is one typical tooth, not an average of many real ones. Where real teeth vary (for example, one or two roots on a maxillary first premolar, or a cusp of Carabelli), one common form was chosen; [`docs/METHODS.md`](docs/METHODS.md) says which, and why.
- **Compared with the literature, not validated.** Every published value that has a counterpart on the finished models was set beside the model's own measurement: 1,152 comparisons, 730 of the 767 with a published spread inside it (some studies were recorded twice; counting each once, 1,096 comparisons and 681 of 718). The tables are in [`literature/comparison/`](literature/comparison/). This is engineering evidence; no dental anatomist has reviewed the teeth.
- **How they were made.** An AI assistant wrote the generator and read the sources under the owner's direction, in November 2026. Three scans from an earlier version of the ToothForm app were looked at on screen as a visual yardstick for the first three tooth types; no geometry was taken from them.

## What each folder holds

| Folder or file | Contents |
|---|---|
| `teeth/NN_<name>/` | One folder per tooth, in Universal numbering (01–32): `tooth_NN_display.glb` (the model, 0.10 mm detail) and `tooth_NN.json` (its numbers in the Universal, FDI and Palmer systems, side, which tooth it mirrors, which way is mesial, measured dimensions, volumes and areas, the form chosen, development ages and anatomy notes with source IDs). The detail model and the STL file go here too when you unpack the release archives. |
| `teeth/index.csv` | All 32 teeth on one sheet |
| `designs/<type>/` | For each tooth type: the full design record (`<type>_design.json`, every measurement, the published values it is compared with, mesh checks, material data) and a plate of pictures (`<type>_plate.png`: five views, close-ups, the tissues, sections along the canals) |
| `literature/` | The recorded published values beside the design's own values, the sources and how each was read, the form facts the designs follow, one comparison table per tooth type, and the result of the verification pass |
| `materials/` | Optical and physical properties of enamel, dentin, cementum and pulp, with sources |
| `anatomy/` | Development ages, anatomy notes, root and canal prevalence, a glossary and dimension tables, with sources |
| `generator/` | The Python source that designs, builds, measures and checks the teeth ([its README](generator/README.md)) |
| `tools/` | `export_stl.py` (STL files from the models) and `make_release.py` (the release archives) |
| `tests/` | Checks of the dataset |
| `docs/` | [`METHODS.md`](docs/METHODS.md) (how the teeth were made and checked, the forms chosen, known differences and limits) and [`DATA.md`](docs/DATA.md) (units, frame, the tissue surfaces, every file and field) |
| `SHA256SUMS` | Checksums of every model file, including those in the release archives |

## Getting the files

This repository holds the display models (0.10 mm, 165 MB for all 32; sizes here are in megabytes of 10⁶ bytes) and all the data. Two archives are published separately, as release files:

| Archive | Contents | Size |
|---|---|---|
| `ToothFormTeeth-1.0.0-detail-glb.zip` | The 32 detail models (0.05 mm), `tooth_NN_detail.glb`, 658 MB unpacked | 428 MB |
| `ToothFormTeeth-1.0.0-stl.zip` | 32 closed whole-tooth STL files at the display level, `tooth_NN_display.stl` | 152 MB |

Each archive holds a `teeth/` folder in the same layout as this repository, plus `RELEASE-README.txt` and copies of `LICENSE-DATA` and `SHA256SUMS`. Either keep it as a separate folder (double-clicking it does that) and point the tools at it (`--detail-root` for `tools/export_stl.py`, `--detail` for `generator/verify_designed.py`), or unpack it into this folder without replacing anything:

```sh
unzip -n ToothFormTeeth-1.0.0-detail-glb.zip -d /path/to/ToothFormTeeth
```

`-n` keeps the repository's own `LICENSE-DATA` and `SHA256SUMS`, which the archive's copies match. Do not drag the unpacked `teeth` folder onto the repository's in Finder or Explorer: replacing folders there deletes the files already in them. Then check the files with:

```sh
shasum -a 256 -c --ignore-missing SHA256SUMS
```

(`sha256sum -c --ignore-missing SHA256SUMS` on Linux; on Windows, `Get-FileHash <file> -Algorithm SHA256` in PowerShell gives one file's checksum to compare with the list.) You can also write the STL files yourself from the display models; this needs only Python 3 and NumPy:

```sh
python3 -B tools/export_stl.py                 # one closed whole-tooth STL per tooth, into stl/
python3 -B tools/export_stl.py --tissues 8 30  # enamel, dentin and pulp solids of #8 and #30
python3 -B tools/export_stl.py --level detail  # from the detail models, once the detail archive is unpacked
```

## Opening the files

The models are life-size, in millimetres. Each tooth stands crown up in its own frame (+Z towards the biting surface, +Y facial); [`docs/DATA.md`](docs/DATA.md) has the details.

- **Blender.** *File › Import › glTF 2.0* opens a `.glb` file as four objects: the enamel surface, the root surface, the enamel–dentin junction and the pulp wall. glTF works in metres, so a tooth is about 0.02 units tall; frame it with *View › Frame Selected*. Hide the enamel surface to see the enamel–dentin junction beneath it; hide the junction and the root surface as well to see the pulp. Blender's STL importer reads millimetres as metres, so set its scale to 0.001 or scale the object afterwards.
- **MeshLab.** *File › Import Mesh* opens the STL files. Open the enamel, dentin and pulp solids (`--tissues`) together to look at the layers.
- **3D Slicer.** Drag the STL files onto the window (or *File › Add Data*). Units are millimetres, as Slicer expects. The tooth's own frame is not a patient frame, so the anatomical view names do not apply to it. The tissue solids load as separate models whose colour and opacity can be set in the *Models* module.
- **Printing.** Open the whole-tooth STL in a slicer such as PrusaSlicer, Cura or Bambu Studio. At 100% a tooth is 18–27 mm long; teaching models are usually printed larger (for example 300–500%). Fine occlusal anatomy prints best on a resin printer. Every whole-tooth STL is closed; on some teeth up to three edges are shared by four triangles where two parts of the surface touch, which a slicer may report and can repair. A printed tooth is a teaching aid, not a dental appliance.
- **Programs.** Any glTF 2.0 reader works (for example trimesh in Python or three.js in a browser). Each mesh carries a `_DEPTH` attribute: enamel or dentin thickness in millimetres at each vertex.

## Rebuilding with the generator

```sh
python3.9 -m venv /tmp/toothform-venv
/tmp/toothform-venv/bin/python -m pip install -r requirements.txt
/tmp/toothform-venv/bin/python -B generator/build_designed.py man_central --out /tmp/toothform-build
```

The pinned packages need Python 3.9 to 3.12 (the published build used 3.9.6); newer Pythons cannot install them. On Windows, use `py -3.9 -m venv`, the environment's `Scripts\python.exe`, and a folder such as `%TEMP%\toothform-build`. Keep build folders outside cloud-synced folders. This rebuilds the mandibular central incisor (#25 and #24) at the published settings in under a minute; with the pinned packages on the same platform (CPython 3.9.6, macOS on Apple silicon) the four model files come out byte for byte the same as the published ones. All sixteen types take about an hour and a half and 6 GB of memory for a molar. [`generator/README.md`](generator/README.md) has every command, including the comparison tables and the verification pass.

To check the dataset itself (needs NumPy):

```sh
python3 -B -m unittest discover -s tests -v
```

## Licences

ToothForm Designed Teeth is source-available and free for noncommercial use. The owner keeps all commercial rights.

| What | Where | Licence |
|---|---|---|
| Code | the Python files in `generator/`, `tools/` and `tests/` | [PolyForm Noncommercial 1.0.0](LICENSE) |
| Models | the `.glb` files here and the `.glb` and `.stl` files of the release archives | [CC BY-NC 4.0](LICENSE-DATA) |
| Data | the `.json` and `.csv` files (including `generator/research/`) and `SHA256SUMS` | [CC BY-NC 4.0](LICENSE-DATA) |
| Images | `overview_16_types.png` and the plates in `designs/` | [CC BY-NC 4.0](LICENSE-DATA) |
| Documents | this README, `docs/`, `generator/README.md`, `CONTRIBUTING.md`, `THIRD_PARTY_NOTICES.md`, `CITATION.cff` | [CC BY-NC 4.0](LICENSE-DATA) |
| Published values in the literature records | `literature/`, `generator/research/`, `generator/references.py`, `anatomy/` | The findings of their authors, credited by citation. The licences here cover the designs, the measurements of the models and the compilation, not the cited works. |
| The name "ToothForm" and its icon | | Not licensed |
| Python packages | `requirements.txt` | Not included; each under its own licence ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)) |

Attribute the models, data, images and documents as **"ToothForm Designed Teeth by Sansar Gupta"**, with a link to CC BY-NC 4.0. The code's required notice is in [`LICENSE`](LICENSE).

## Commercial licences

Commercial use of any part of this repository is not licensed. To ask about a commercial licence, open an issue on this repository titled "Commercial licence" and say briefly what you would like to do. There is no email address for this.

## How to cite

[`CITATION.cff`](CITATION.cff) holds the citation; GitHub shows it as "Cite this repository". In text:

> Gupta S. ToothForm Designed Teeth, version 1.0.0 [data set]. 2026. Designed 3D models of the 32 permanent teeth with measurements and sources. Licensed under CC BY-NC 4.0 (models and data) and PolyForm Noncommercial 1.0.0 (code).

Please also cite the published sources for any value you use from the literature records.

## Contributing

Issues are welcome, especially corrections from dental anatomists. Pull requests are not accepted yet. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

Educational models. Designed, not scanned or measured from real teeth. Not reviewed by a dental anatomist. Not validated. Not a medical device. Not for diagnosis, treatment planning, or making restorations, guides or appliances for patients. No warranty. Check against authoritative references.
