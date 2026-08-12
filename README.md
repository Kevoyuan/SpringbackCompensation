# Springback Compensation

Research code and reference data for **iterative FE simulation of deviation
compensation in deep-drawn sheet-metal parts**.

The project reconstructs an AutoForm springback result as a B-spline surface,
measures its deviation from the target along the target-surface normals, and
creates a compensated tool for the next FE iteration. The method was developed
for a TUM semester thesis on an aluminium deep-drawing demonstrator.

![Iterative compensation workflow](workflow.png)

## Research question

Springback is the elastic shape change that remains after a formed sheet is
released from its tool. For aluminium parts, the resulting dimensional error can
be large enough to prevent assembly. This repository investigates whether the
tool surface can be corrected iteratively so that the released part approaches
the nominal target geometry despite uncertain material and process parameters.

The study compares two compensation factors (`alpha = 0.8` and `alpha = 0.5`)
and three ways to reduce an ensemble of 30 noisy FE simulations to one
compensation surface:

| Strategy | Definition at each B-spline control point | Observed behaviour |
| --- | --- | --- |
| `mean` | Arithmetic mean of the 30 simulated points | Stable near convergence |
| `median` | Coordinate-wise median of the 30 simulated points | Similar to mean and less sensitive to outliers |
| `max` | Simulated point farthest from the target | Fast for large initial errors, but can over-compensate |

In the thesis experiments, `alpha = 0.8` reached the part tolerance after about
three iterations and `alpha = 0.5` after about four. The `max` strategy reduced
large deviations fastest in early iterations; close to convergence it could bend
the tool excessively and cause self-intersection. A promising follow-up is
therefore to use `max` early and switch to `mean` or `median` later.

These results describe the included case study. They are not a general guarantee
for other geometries, materials, meshes, or AutoForm settings.

## Results and visual validation

The aggregate evaluation-point deviation decreases across all three strategies.
With `alpha = 0.8`, the case study reaches its final reported state after three
compensation iterations; the more conservative `alpha = 0.5` case uses four.

| `alpha = 0.8` | `alpha = 0.5` |
| --- | --- |
| ![Mean evaluated point deviation for alpha 0.8](Diagramm/alpha%20=%200,8.png) | ![Mean evaluated point deviation for alpha 0.5](Diagramm/alpha%20=%200,5.png) |

The interactive section tool compares the target/reference geometry (green) with
the simulated springback result (red) at a movable x-position. It is used to
check both ICP alignment and the remaining local profile deviation instead of
relying only on one global scalar metric.

![Interactive section comparison of target and simulated part](section.png)

## Method

```text
AutoForm ensemble (30 STL results per iteration)
        │
        ▼
rigid ICP alignment on the part-bottom reference region
        │
        ▼
flange trimming and structured surface-grid generation
        │
        ▼
B-spline approximation with a shared knot vector
        │
        ▼
mean / median / maximum-deviation aggregation
        │
        ▼
normal deviation × alpha × local beta weighting
        │
        ▼
inverse control-point displacement → STEP tool for next iteration
```

The compensation update is

```text
C_(i+1) = C_i - alpha · beta · projection_normal(S_i - T)
```

where `T` is the target surface, `S_i` is the aggregated springback surface,
and `C_i` is the current tool. `beta` is a fifth-order smoothstep of the local
deviation normalized by the global maximum. It suppresses unnecessary local
bending where the error is already small.

The FE model in the accompanying notes uses a punch, blank, blank holder, and
die; EPS-11 shell elements were selected for final springback validation. The 30
simulations vary material and process inputs (including Young's modulus, yield
and tensile properties, anisotropy, and blank-holder force). AutoForm and CATIA
are external to this repository and cannot be redistributed here.

## Repository layout

```text
.
├── src/springback_compensation/  # tested, dependency-light numerical core
├── tests/                        # unit tests for aggregation and compensation
├── data/
│   ├── Simulation/               # example AutoForm springback export
│   └── targets/                  # target and compensated STL/STEP snapshots
├── targetgridpoints/             # refinement stages of the target surface grid
├── mesh_ausgerichtet/            # aligned ensemble meshes from the case study
├── Diagramm/                     # thesis evaluation data, plots, and plot scripts
├── legacy/                       # index of exploratory research scripts
├── try_out.py                    # original interactive end-to-end prototype
├── tryout.yaml                   # archived Windows conda environment lock
└── workflow.png / section.png    # workflow and section-view illustrations
```

The root-level scripts are preserved for traceability to the thesis. They were
written against Vedo 2021, PythonOCC 7.5, Windows paths, and a local AutoForm
folder layout. Most execute work at import time and some open interactive GUI
windows. Treat them as research prototypes, not as a stable public API. See
[`legacy/README.md`](legacy/README.md) for a script-by-script map and known
limitations.

For a detailed mapping from the thesis and tool-model notes to source files,
assumptions, and reproducibility gaps, see
[`docs/METHOD_TO_CODE.md`](docs/METHOD_TO_CODE.md).

## Installation

The tested numerical core only requires Python 3.9+ and NumPy:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e '.[test]'
pytest
```

For mesh processing and plots:

```bash
python -m pip install -e '.[research,test]'
```

STEP export additionally requires `pythonocc-core`, which is most reliably
installed from conda-forge:

```bash
conda create -n springback -c conda-forge python=3.9 pythonocc-core=7.5
conda activate springback
python -m pip install -e '.[research,test]'
```

`tryout.yaml` is retained as an exact historical environment snapshot. It pins
Windows-specific binaries from 2022 and is useful for archival reproduction, not
as the recommended development environment.

## Using the numerical core

```python
import numpy as np

from springback_compensation import (
    aggregate_control_points,
    beta_weights,
    compensate_control_points,
    normalized_deviation,
)

# Shape: (30 simulations, n matching control points, xyz)
simulations = np.load("simulated_control_points.npy")
target = np.load("target_control_points.npy")
current_tool = np.load("current_tool_control_points.npy")
target_normals = np.load("target_normals.npy")

representative = aggregate_control_points(simulations, target, strategy="median")
deviation = np.linalg.norm(representative - target, axis=1)
beta = beta_weights(normalized_deviation(deviation), order=5)

next_tool, compensation_vectors, raw_deviation = compensate_control_points(
    target,
    current_tool,
    representative,
    alpha=0.8,
    beta=beta,
    normals=target_normals,
)
```

The functions validate shapes, finite values, and parameter ranges. Normals are
explicit inputs because they must be consistently oriented on the target surface;
estimating them independently on every simulated point cloud can flip signs and
change the physical direction of compensation.

## Data provenance and reproducibility

- `data/targets/` contains the target geometry and tool snapshots produced by the
  studied iterations and strategies.
- `mesh_ausgerichtet/` contains 30 aligned meshes, corresponding to the stochastic
  ensemble used by one iteration of the study.
- `Diagramm/combined_csv_*.csv` contains the aggregated deviation series behind
  the result plots.
- Intermediate AutoForm project files and the complete 30-result ensemble for
  every iteration are not included. The full legacy pipeline therefore requires
  those external exports and path adaptation before it can be rerun end to end.
- CAD/mesh files use millimetres in the case study; the numerical core itself is
  unit-agnostic as long as all inputs use the same unit.

## Development

Contributions should keep reusable calculations in `src/`, keep I/O and GUI code
in scripts, add tests for numerical behaviour, and avoid committing generated
caches or machine-specific paths. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Citation

If this repository supports academic work, please cite the software metadata in
[`CITATION.cff`](CITATION.cff). The thesis PDF is not redistributed by this
repository.

## License

Code is available under the [MIT License](LICENSE). Check the licensing and
confidentiality constraints of any external AutoForm, CATIA, or industrial model
data before redistribution.
