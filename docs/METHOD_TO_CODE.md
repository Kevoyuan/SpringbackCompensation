# Method-to-code map

This document connects the semester thesis, the tool-model notes, and the files
in this repository. It is intended to prevent two common reproducibility errors:
running geometry-specific prototypes as if they were general software, and
changing the sign or reference frame of the physical compensation update.

## Model assumptions from the notes

The case study represents a deep-drawing process with punch (`Stempel`), blank
(`Blech`), blank holder (`Blechhalter`/`Niederhalter`), and die (`Matrize`). The
notes specify EPS shell elements with 11 through-thickness integration layers for
final validation. The stochastic FE ensemble varies:

| Variable | Nominal | Range in notes |
| --- | ---: | ---: |
| Young's modulus | 70,000 MPa | ±5% |
| Initial yield stress | 146.8 MPa | ±10% |
| Tensile strength | 301.1 MPa | ±10% |
| Mean anisotropy coefficient | 0.71 | ±10% |
| Blank-holder force | 538.0 kN | ±10% |

The notes show the hand-off as `AutoForm result → STL → Python`, followed by a
compensated STEP tool returned to AutoForm. FE setup and execution therefore
remain outside the Python repository.

## Pipeline mapping

| Research step | Purpose | Repository implementation or evidence | Reproducibility status |
| --- | --- | --- | --- |
| FE ensemble | Predict springback under uncertain inputs | External AutoForm; one example in `data/Simulation/` | Partial: solver/project files and all ensembles are not included |
| Target definition | Use the part before springback as nominal geometry | `data/targets/target_AF_bs.stl` | Included |
| Rigid alignment | Remove translation/rotation so measured error represents springback | `creategrid.py`, `alignment_test.py`; aligned examples in `mesh_ausgerichtet/` | Geometry-specific crop/reference regions are hard-coded |
| Flange trimming | Avoid invalid overlap with the fixed tool portion and blank holder | `creategrid.py`, `cut_with_plane.py`, `part_cut.py` | Geometry-specific |
| Structured sampling | Create corresponding points across target and simulations | `mesh2grid.py`, `targetgridpoints/` | Algorithm included; tied to Vedo 2021 and case-study dimensions |
| B-spline reconstruction | Convert STL meshes to editable, compact surfaces | `utilities.py`, `stp2surf.py`, `BsplineSurface.py` | Included with legacy dependencies |
| Ensemble aggregation | Reduce 30 stochastic surfaces using mean, median, or maximum deviation | `src/springback_compensation/compensation.py` | Tested, reusable |
| Normal deviation | Compensate in the target-surface normal direction rather than only global y | `compensate_control_points(..., normals=...)` | Tested; caller must supply consistently oriented target normals |
| Local beta scaling | Prioritize large errors and suppress local over-bending | `beta_weights` and `normalized_deviation` | Tested, reusable |
| Tool update | Apply the weighted inverse deviation to the current tool | `compensate_control_points` | Tested, reusable |
| STEP export | Return compensated B-spline surface to CAD/FE | `surf2stp.py` and snapshots in `data/targets/` | Requires PythonOCC/OpenCascade |
| Convergence inspection | Compare section profiles and global deviation by iteration | `slider_section.py`, `alignment_check.py`, `Diagramm/` | Plots/data included; some interactive inputs are missing |

## Coordinate and sign convention

For matching control point `j` in iteration `i`:

```text
raw deviation       d_j = S_i,j - T_j
normal deviation    d_n = dot(d_j, n_j) n_j
compensation         c_j = -alpha beta_j d_n
next tool        C_i+1,j = C_i,j + c_j
```

`n_j` must be a non-zero, consistently oriented target-surface normal. The sign
of `d_n` is meaningful. Taking only the Euclidean magnitude or estimating PCA
normals independently on every simulated surface can silently reverse a local
update. The modern numerical API therefore receives normals explicitly.

## What the result files support

The thesis reports that all studied strategies brought the case-study part into
tolerance: approximately three compensation iterations for `alpha = 0.8` and
four for `alpha = 0.5`. At `alpha = 0.8`, the final global deviations reported
for the third iteration include 0.338 mm (`max`), 0.307 mm (`mean`), and
0.319 mm (`median`). `max` improved large deviations fastest in the first two
iterations but could cause excessive local curvature and tool self-intersection
near convergence. `Diagramm/` contains the corresponding iteration series and
plots.

These values validate the method on one aluminium demonstrator. They should not
be used as acceptance thresholds for a different part without mesh, material,
and process validation.

## Known gaps before end-to-end automation

1. Replace all `X:/` paths and interactive prompts in `try_out.py` with a typed
   configuration and command-line interface.
2. Obtain a redistributable, complete fixture: target, current tool, all 30
   springback exports, and expected next-tool control points for one iteration.
3. Make alignment and trimming regions configurable rather than embedding the
   demonstrator's coordinates.
4. Pin and test a current Vedo/Trimesh/OpenCascade stack, or isolate the original
   2022 Windows environment in a container/conda lock.
5. Add geometry regression tests for ICP alignment, grid correspondence, B-spline
   reconstruction error, STEP round trips, and self-intersection detection.
