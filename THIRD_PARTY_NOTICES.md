# Third-party notices

## Python packages (not bundled)

The generator, the tools and the tests use the Python packages below. None of them is included in this repository or in the release files it will have; `pip install -r requirements.txt` downloads them from the Python Package Index under their own licences. The versions are those that built the teeth in this repository (the build of 2026-11-18).

| Package | Version | Licence | Used by |
|---|---|---|---|
| NumPy | 1.26.4 | BSD-3-Clause | everything |
| SciPy | 1.13.1 | BSD-3-Clause | generator |
| scikit-image | 0.24.0 | BSD-3-Clause | generator (marching cubes, used for distance fields and quick meshes) |
| Pillow | 11.3.0 | MIT-CMU (HPND) | generator (plates and overview pictures) |
| NetworkX | 3.2.1 | BSD-3-Clause | dependency of scikit-image |
| imageio | 2.35.1 | BSD-2-Clause | dependency of scikit-image |
| tifffile | 2024.8.30 | BSD-3-Clause | dependency of scikit-image |
| lazy_loader | 0.4 | BSD-3-Clause | dependency of scikit-image |
| packaging | 26.3 | Apache-2.0 OR BSD-2-Clause | dependency of scikit-image |

The binary wheels of NumPy and SciPy include further libraries (for example OpenBLAS and the GCC runtime libraries) under their own terms, listed in each package's licence file. trimesh is not needed by any script here. The STL exporter, the release script and the tests need only NumPy and the Python standard library.

## No third-party geometry

Every model file here was written by the generator in `generator/` from its own design numbers. No scan, mesh or other geometry from anyone else is included, copied, traced or fitted. During the design of the first three tooth types (#8, #6 and #30), three scans from an earlier version of the ToothForm app were looked at on screen as a visual yardstick; no geometry was taken from them, and they are not part of this dataset.

## Cited works

The literature records (`literature/`, `generator/research/`, `generator/references.py`, `anatomy/`) set the designs beside values published by other authors. Those values are the authors' findings and are credited to them by citation; the licences of this repository cover the designs, the measurements of the models and the compilation, not the cited works. No text, figures or table images from the cited works are reproduced.

## Fonts

The plates and the overview picture were drawn with the operating system's own fonts (Helvetica on macOS); no font file is included.

## Names

"ToothForm" and the ToothForm icon are not licensed by this repository.
