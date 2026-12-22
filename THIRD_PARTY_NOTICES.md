# Third-party notices

## Python packages (not bundled)

The generator, the tools and the tests use the Python packages below. None of them is included in this repository or in its release files; `pip install -r requirements.txt` downloads them from the Python Package Index under their own licences. The versions are those that built the teeth in this repository (the build of 2026-12-22).

| Package | Version | Licence | Used by |
|---|---|---|---|
| NumPy | 1.26.4 | BSD-3-Clause | everything |
| SciPy | 1.13.1 | BSD-3-Clause | generator |
| Pillow | 11.3.0 | MIT-CMU (HPND) | generator (plates and overview pictures) |

The binary wheels of NumPy and SciPy include further libraries (for example OpenBLAS and the GCC runtime libraries) under their own terms, listed in each package's licence file. trimesh is not needed by any script here. The STL exporter, the release script and the tests need only NumPy and the Python standard library.

## No third-party geometry

Every model file here was written by the generator in `generator/` from its own design numbers. No scan, mesh or other geometry from anyone else is included, copied, traced or fitted. During the design of the first generation, three scans from an earlier version of the ToothForm app were looked at on screen as a visual yardstick, and during the third generation published photographs, micro-CT pictures and online tooth viewers were looked at in the same way; no geometry was taken from any of them, and none is part of this dataset.

## Cited works

The literature records (`literature/`, `generator/research/`, `generator/references.py`, `anatomy/`) set the designs beside values published by other authors. Those values are the authors' findings and are credited to them by citation; the licences of this repository cover the designs, the measurements of the models and the compilation, not the cited works. No text, figures or table images from the cited works are reproduced.

## Fonts

The plates and the overview picture were drawn with the operating system's own fonts (Helvetica on macOS); no font file is included.

## Names

"ToothForm" and the ToothForm icon are not licensed by this repository.
