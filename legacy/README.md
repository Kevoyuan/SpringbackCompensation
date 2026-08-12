# Legacy research scripts

These scripts are preserved in their original locations so thesis references,
imports, and relative data paths remain understandable. They are exploratory
workflows rather than an installed package.

| Script | Role | Important caveat |
| --- | --- | --- |
| `try_out.py` | Original interactive compensation workflow | Uses `X:/` paths, executes at import, and needs external AutoForm results |
| `creategrid.py` | Aligns simulated/measured meshes and creates structured grids | Geometry-specific crop boxes and ICP regions are hard-coded |
| `mesh2grid.py` | Generates and relaxes a surface-conforming grid | Written against the Vedo 2021 API and case-study dimensions |
| `stp2surf.py` | Reads B-spline surfaces from STEP | Assumes a particular STEP entity structure |
| `surf2stp.py` | Writes B-spline surfaces to STEP | Requires conda-installed PythonOCC/OpenCascade |
| `alignment_test.py` | ICP alignment experiment and visual inspection | Interactive and geometry-specific |
| `alignment_check.py` | Section-based alignment check | References a mesh filename not included in the repository |
| `slider_section.py` | Interactive section comparison | Opens a Vedo GUI and expects generated intermediate meshes |
| `cut_*.py`, `part_cut.py` | Geometry cutting experiments | Hard-coded input/output files; one path uses a Windows separator |
| `targetgridpoints.py`, `test_creatgrids.py` | Grid-generation experiments | Execute immediately and overwrite output files |
| `Diagramm/*.py` | Thesis result plotting | Some expect the working directory to be `Diagramm/` |

## Modernization boundary

The reusable aggregation, beta weighting, and control-point update now live in
`src/springback_compensation/compensation.py` with unit tests. The remaining
legacy scripts should be migrated incrementally only when the corresponding FE
inputs and a representative geometry regression fixture are available. Moving or
rewriting all scripts without those fixtures would make the thesis results harder,
not easier, to reproduce.
