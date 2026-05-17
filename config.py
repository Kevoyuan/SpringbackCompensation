"""
Configuration file for SpringbackCompensation project.
All paths should be defined here and imported where needed.
"""
import os
from pathlib import Path

# Base directory (project root)
BASE_DIR = Path(__file__).parent.resolve()

# Data directories (relative to BASE_DIR)
DATA_DIR = BASE_DIR / "data"
TARGETS_DIR = DATA_DIR / "targets"
GRIDS_SIMULATED_DIR = BASE_DIR / "grids_simulated"
TARGET_GRIDPOINTS_DIR = BASE_DIR / "targetgridpoints"
MESH_AUSGERICHTET_DIR = BASE_DIR / "mesh_ausgerichtet"

# Output directories
TARGET_FIT_SURF_DIR = BASE_DIR / "target_fit_surf"
SIMULATED_FIT_SURF_DIR = BASE_DIR / "simulated_fit_surf"
DIAGRAMM_DIR = BASE_DIR / "Diagramm"
TEST_DIR = BASE_DIR / "test"

# Results directory (can be overridden by environment variable or config)
# Default to relative path within project, but can be changed to absolute path if needed
ERGEBNISSE_DIR = BASE_DIR / "Ergebnisse"

# Example: If you want to use an absolute path, uncomment and modify the following line:
# ERGEBNISSE_DIR = Path("/absolute/path/to/Ergebnisse")

# Ensure directories exist
def ensure_directories():
    """Create all necessary directories if they don't exist."""
    dirs_to_create = [
        DATA_DIR,
        TARGETS_DIR,
        GRIDS_SIMULATED_DIR,
        TARGET_GRIDPOINTS_DIR,
        MESH_AUSGERICHTET_DIR,
        TARGET_FIT_SURF_DIR,
        SIMULATED_FIT_SURF_DIR,
        DIAGRAMM_DIR,
        TEST_DIR,
        ERGEBNISSE_DIR,
    ]
    for dir_path in dirs_to_create:
        dir_path.mkdir(parents=True, exist_ok=True)

# File paths
TARGET_STL_FILE = TARGETS_DIR / "target_AF_bs.stl"
TARGET_GRIDPOINTS_FINAL = TARGET_GRIDPOINTS_DIR / "gridpointsfinal.csv"
SIMULATED_DISTANCE_CSV = BASE_DIR / "simulatedDistance.csv"
SIM_LAST_ITER_DIFF_CSV = BASE_DIR / "simLastIterDiff.csv"
SIM_MAX_DIFF_CSV = BASE_DIR / "simMaxDiff.csv"
SIM_MEAN_DIFF_CSV = BASE_DIR / "simMeanDiff.csv"
SIM_MEDIAN_DIFF_CSV = BASE_DIR / "simMedianDiff.csv"

# Parameters (can also be moved here for central configuration)
FIT_WEIGHT = 0.5
FIT_NUM_ITERATION = 4
STRATEGIE = 'mean'

# B-Spline parameters
OPT_DEGREE_U = 3
OPT_DEGREE_V = 2
OPT_NUMCTRLPTS_U = 54
OPT_NUMCTRLPTS_V = 84
SIZE_U = 97
SIZE_V = 161
