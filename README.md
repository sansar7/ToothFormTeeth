# ToothForm Designed Teeth

Thirty-two permanent teeth for dental students, teachers and researchers: 3D models with enamel, dentin and pulp, every measurement of each model, how it compares with published values, and the sources. Source-available, free for noncommercial use.

![The sixteen tooth types: buccal view, occlusal view and faciolingual section of each](overview_16_types.png)

> **Disclaimer.** These are educational models. They were **designed**, not scanned or measured from real teeth. They have **not been reviewed by a dental anatomist** and are **not validated**. They are **not a medical device** and must not be used for diagnosis, treatment planning, or making restorations, guides or appliances for patients. They come with **no warranty** of any kind. Check anything that matters against authoritative references.

> **Status: version 3.0.0, built 2026-12-22.** The models, measurements, comparison tables and counts here describe the build of 2026-12-22, the third generation of the designs; the version number follows the generation. [`docs/history/`](docs/history/) keeps the records of all three: the first (2026-11-18, not released), the second (2026-11-29, version 2.0.0) and [this one](docs/history/2026-12-22-third-generation.md). A later version may revise the designs, and its models and numbers will then differ from these.

## What these teeth are

- **Designed, not scanned.** Each of the sixteen tooth types of the permanent dentition was designed once, by a computer program (the generator in `generator/`), as a right tooth with enamel, dentin and pulp. The design follows textbook descriptions of the tooth's form and published average dimensions. No real tooth was scanned, measured or copied.
- **Left teeth are mirror images.** Each left tooth is the exact mirror image of the right tooth of the same type, giving 32 teeth. A real mouth is not perfectly symmetrical.
- **Idealised.** Each model is one typical tooth, not an average of many real ones. Where real teeth vary (for example, one or two roots on a maxillary first premolar, or a cusp of Carabelli), one common form was chosen; [`docs/METHODS.md`](docs/METHODS.md) says which, and why.
- **Compared with the literature, not validated.** Every published value that has a counterpart on the finished models was set beside the model's own measurement: <!-- generated:comparison-counts -->1,742 comparisons, 1,246 of the 1,307 with a published spread inside it<!-- /generated:comparison-counts --> (some values were recorded more than once; counting each once, <!-- generated:comparison-counts-once -->1,678 comparisons, 1,189 of the 1,250 with a published spread inside it<!-- /generated:comparison-counts-once -->). The tables are in [`literature/comparison/`](literature/comparison/). This is engineering evidence; no dental anatomist has reviewed the teeth.
- **How they were made.** An AI assistant, with AI helpers, wrote the generator and the designs and read the sources under the owner's direction, in November and December 2026. Published photographs and micro-CT pictures, online viewers of teeth and, for the first generation, three scans from an earlier version of the ToothForm app were looked at on screen as a visual yardstick; no geometry was taken from them.

## What each folder holds

| Folder or file | Contents |
|---|---|
| `teeth/NN_<name>/` | One folder per tooth, in Universal numbering (01–32): `tooth_NN_display.glb` (the model, on a 0.10 mm grid) and `tooth_NN.json` (its numbers in the Universal, FDI and Palmer systems, side, which tooth it mirrors, which way is mesial, measured dimensions, volumes and areas, the form chosen, development ages and anatomy notes with source IDs). The detail model and the STL file go here too, from the release files (below). |
| `teeth/index.csv` | All 32 teeth on one sheet |
| `designs/<type>/` | For each tooth type: the full design record (`<type>_design.json`, every measurement, the published values it is compared with, mesh checks, material data) and a plate of pictures (`<type>_plate.png`: five views, close-ups, the tissues, sections along the canals) |
| `literature/` | The recorded published values beside the design's own values, the sources and how each was read, the form facts the designs follow, one comparison table per tooth type, and the result of the verification pass |
| `materials/` | Optical and physical properties of enamel, dentin, cementum and pulp, with sources |
| `anatomy/` | Development ages, anatomy notes, root and canal prevalence, a glossary and dimension tables, with sources |
| `generator/` | The Python source that designs, builds, measures and checks the teeth ([its README](generator/README.md)) |
| `tools/` | `export_stl.py` (STL files from the models) and `make_release.py` (the release archives) |
| `tests/` | Checks of the dataset |
| `docs/` | [`METHODS.md`](docs/METHODS.md) (how the teeth were made and checked, the forms chosen, known differences and limits) and [`DATA.md`](docs/DATA.md) (units, frame, the tissue surfaces, every file and field); `history/` keeps a dated record of each generation |
| `SHA256SUMS` | Checksums of every model file of the build described here, including the detail and STL files that are not in the repository |

## Getting the files

This repository holds the display models (0.10 mm grid, <!-- generated:display-size -->166 MB<!-- /generated:display-size --> for all 32; sizes here are in megabytes of 10⁶ bytes) and all the data. The detail models and the STL files are not in it. They are published on the repository's [Releases page](https://github.com/sansar7/ToothFormTeeth/releases) as two archives per version, built by `tools/make_release.py`. **The archives of version 3.0.0 are not published yet:** the ones there now are those of version 2.0.0, which hold the second generation of the teeth and match neither the models nor the `SHA256SUMS` here. Until then, the STL files can be written from the display models and the detail models from a build (both below).

| Archive | Contents |
|---|---|
| `ToothFormTeeth-<version>-detail-glb.zip` | The 32 detail models (0.05 mm grid), `tooth_NN_detail.glb`, <!-- generated:detail-size -->661 MB<!-- /generated:detail-size --> unpacked |
| `ToothFormTeeth-<version>-stl.zip` | 32 closed whole-tooth STL files at the display level, `tooth_NN_display.stl` |

Each archive holds a `teeth/` folder in the same layout as this repository, plus `RELEASE-README.txt` and copies of `LICENSE-DATA` and `SHA256SUMS`. Either keep it as a separate folder and point the tools at it (`--detail-root` for `tools/export_stl.py`, `--detail` for `generator/verify_designed.py`), or unpack it into this folder without replacing anything:

```sh
unzip -n ToothFormTeeth-<version>-detail-glb.zip -d <repository folder>          # macOS, Linux
tar -xkf ToothFormTeeth-<version>-detail-glb.zip -C <repository folder>          # Windows 10 or later
```

`-n` and `-k` keep the repository's own `LICENSE-DATA` and `SHA256SUMS`, which the archive's copies match. Do not drag the unpacked `teeth` folder onto the repository's in Finder or Explorer: replacing folders there deletes the files already in them. Then, from the repository folder, check the files:

```sh
shasum -a 256 -c --ignore-missing SHA256SUMS      # macOS
sha256sum -c --ignore-missing SHA256SUMS          # Linux
```

On Windows, in PowerShell:

```powershell
Get-Content SHA256SUMS | ForEach-Object {
  $hash, $path = $_ -split '  ', 2
  if (Test-Path $path) { "{0}: {1}" -f $path, $(if ((Get-FileHash $path -Algorithm SHA256).Hash -eq $hash) {'OK'} else {'FAILED'}) }
}
```

The Linux check was run on the files here on 22 December 2026; the Windows commands have not been tested.

**Making the files yourself.** The STL files can be written now from the display models here, and they match `SHA256SUMS`. This needs Python 3 and NumPy (`python3 -m pip install numpy==1.26.4`; on Windows, `py -m pip install numpy==1.26.4` and `py` in place of `python3`):

```sh
python3 -B tools/export_stl.py                 # one closed whole-tooth STL per tooth, into stl/teeth/
python3 -B tools/export_stl.py --tissues 8 30  # enamel, dentin and pulp solids of #8 and #30
python3 -B tools/export_stl.py --level detail  # from detail models in the tooth folders (or --detail-root <folder>)
```

The detail models come only from a build: `generator/build_designed.py` (below) writes them into the build folder as `<type>/tooth_NN_detail.glb`. A build from the sources here, on the platform that built these files (CPython 3.9.6 with the pinned packages, macOS on Apple silicon), should give the model files listed in `SHA256SUMS`; this was checked for one tooth type, and on Linux for all sixteen (below). [`generator/README.md`](generator/README.md) shows how to assemble a build into this folder (`make_library.py --with-detail` copies the detail models into the tooth folders) and how `make_release.py` packs it into the two archives.

## Opening the files

The models are life-size, in millimetres. Each tooth stands crown up in its own frame (+Z towards the biting surface, +Y facial); [`docs/DATA.md`](docs/DATA.md) has the details. The notes below follow each program's usual menus; they have not been tried with these files.

- **Blender.** *File › Import › glTF 2.0* should import a `.glb` file as four meshes under one parent: the enamel surface, the root surface, the enamel–dentin junction and the pulp wall. glTF works in metres, so a tooth is about 0.02 units tall; frame it with *View › Frame Selected*. Hide the enamel surface to see the enamel–dentin junction beneath it; hide the junction and the root surface as well to see the pulp. Blender's STL importer reads millimetres as metres, so set its scale to 0.001 or scale the object afterwards.
- **MeshLab.** *File › Import Mesh* opens STL files. Open the enamel, dentin and pulp solids (`--tissues`) together to look at the layers.
- **3D Slicer.** Drag the STL files onto the window (or *File › Add Data*). Units are millimetres, as Slicer expects. The tooth's own frame is not a patient frame, so the anatomical view names do not apply to it. The tissue solids load as separate models whose colour and opacity can be set in the *Models* module.
- **Printing.** Open the whole-tooth STL in a slicer such as PrusaSlicer, Cura or Bambu Studio. At 100% a tooth prints at life size (its length is `overall_length` in its `tooth_NN.json`); teaching models are usually printed larger (for example 300–500%). Fine occlusal anatomy prints best on a resin printer. Every whole-tooth STL is a closed, manifold surface: each edge is shared by exactly two triangles. A printed tooth is a teaching aid, not a dental appliance.
- **Programs.** Any glTF 2.0 reader works (for example trimesh in Python or three.js in a browser). Each mesh carries a `_DEPTH` attribute: enamel or dentin thickness in millimetres at each vertex.

## Rebuilding with the generator

The generator needs Python 3.9, 3.10, 3.11 or 3.12; newer versions cannot install the pinned packages. On macOS, `/usr/bin/python3` is 3.9 (the first run may ask to install the command line developer tools).

```sh
python3 --version
python3 -m venv /tmp/toothform-venv
/tmp/toothform-venv/bin/python -m pip install -r requirements.txt
/tmp/toothform-venv/bin/python -B generator/build_designed.py man_central --out /tmp/toothform-build
```

On Windows, in Command Prompt (not tested):

```bat
py --version
py -3.12 -m venv %TEMP%\toothform-venv
%TEMP%\toothform-venv\Scripts\python.exe -m pip install -r requirements.txt
%TEMP%\toothform-venv\Scripts\python.exe -B generator\build_designed.py man_central --out %TEMP%\toothform-build --font C:\Windows\Fonts\arial.ttf
```

(use `-3.9`, `-3.10` or `-3.11` instead of `-3.12` for the version you have). Off macOS, the plates need a TrueType font named with `--font`; their lettering then differs from the plates here. Keep build folders outside the repository and outside cloud-synced folders.

This rebuilds the mandibular central incisor (#25 and #24) in about 12 seconds. All sixteen types take about four minutes with `--jobs 3`, and a molar needs about 3 GB of memory. The seeds of the natural irregularity are fixed and the packages pinned, so that the same generator sources on the same platform give the same files; other platforms may differ in the last bits of floating-point results. For this build that was checked twice. On the platform that built these files, a second build of the mandibular central incisor with `--date 2026-12-22` gave the same four model files, design record and plate, byte for byte. On Linux (x86-64, CPython 3.12.3, the pinned packages), a build of all sixteen types gave all 32 display models and 20 of the 32 detail models byte for byte; the other 12 detail models (#2, #3, #5, #8, #20, #22 and their mirror images) have the same size but not the same bytes, and every number in the sixteen design records is the same. Windows has not been tested. The build date is written into the design record, not the models, so without `--date 2026-12-22` only the design record differs, in that date. [`generator/README.md`](generator/README.md) has every command, including the comparison tables, the verification pass and the full refresh.

To check the dataset itself (needs only NumPy: `python3 -m pip install numpy==1.26.4`):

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
| Documents | this README, `docs/`, `generator/README.md`, `literature/form_facts.md`, `literature/comparison/*.md`, `CONTRIBUTING.md`, `THIRD_PARTY_NOTICES.md`, `CITATION.cff` | [CC BY-NC 4.0](LICENSE-DATA) |
| Published values in the literature records | `literature/`, `generator/research/`, `generator/references.py`, `anatomy/` | The findings of their authors, credited by citation. The licences here cover the designs, the measurements of the models and the compilation, not the cited works. |
| The name "ToothForm" and its icon | | Not licensed |
| Python packages | `requirements.txt` | Not included; each under its own licence ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)) |

Attribute the models, data, images and documents as **"ToothForm Designed Teeth by Sansar Gupta"**, with a link to CC BY-NC 4.0. The code's required notice is in [`LICENSE`](LICENSE).

## Commercial licences

Commercial use of any part of this repository is not licensed. To ask about a commercial licence, open an issue on this repository with the *Commercial licence* form and say briefly what you would like to do. There is no email address for this.

## How to cite

[`CITATION.cff`](CITATION.cff) holds the citation (GitHub shows such a file as "Cite this repository"). In text:

> Gupta S. ToothForm Designed Teeth [data set]. Version 3.0.0. 2026. Designed 3D models of the 32 permanent teeth with measurements and sources. Licensed under CC BY-NC 4.0 (models and data) and PolyForm Noncommercial 1.0.0 (code).

Please also cite the published sources for any value you use from the literature records.

## Contributing

Issues are welcome, especially corrections from dental anatomists: open an issue and choose a form (*Anatomy or data correction*, *File or script problem*, *Commercial licence* or *Question*). Pull requests are not accepted yet. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

Educational models. Designed, not scanned or measured from real teeth. Not reviewed by a dental anatomist. Not validated. Not a medical device. Not for diagnosis, treatment planning, or making restorations, guides or appliances for patients. No warranty. Check against authoritative references.
