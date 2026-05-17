import glob
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

""" 
in tryout.py,

save the "simulated mean evaluated point deviations" after plotting,

use code: np.savetxt("simulated mean evaluated point deviations.txt", simMeanEvalDiffIterations, delimiter=",")
"""
# Use relative path from project root
BASE_DIR = Path(__file__).parent.parent.resolve()
ERGEBNISSE_DIR = BASE_DIR / "Ergebnisse"
DIAGRAMM_DIR = BASE_DIR / "Diagramm"

alpha = 0.5
strategy = 'median'
# read deviation of iteration 0
Iteration0_path = ERGEBNISSE_DIR / "i0" / "simulated mean evaluated point deviations.txt"
Iteration0 = open(Iteration0_path, "r")
lines = Iteration0.readlines()
# print(lines)
# print(len(lines))
Iteration0.close()

# get all *.txt files from all subdirectories

all_files = glob.glob(
    str(ERGEBNISSE_DIR / strategy / str(alpha) / "*" / "simulated mean evaluated point deviations.txt"))

for file in all_files:
    deviation = pd.read_csv(file)
combined_csv = pd.concat([pd.read_csv(f) for f in all_files])

# merge all txt files into one
combined_csv.to_csv(DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv", index=False, encoding='utf-8-sig')

# transpose row to column
pd.read_csv(DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv", header=None).T.to_csv(
    DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv", header=False, index=False)

# add header
df = pd.read_csv(DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv", names=["Deviation"])

# adding line of iteration 0
df.loc[-1] = lines
df.index += 1  # shifting index
df.sort_index(inplace=True)

df.to_csv(DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv")
# print("Data frame")
# print(df)

x, y = np.genfromtxt(str(DIAGRAMM_DIR / f"combined_csv_{strategy}_{str(alpha)}.csv"), delimiter=',', unpack=True)
plt.xticks(np.arange(0, len(x), step=1))
plt.plot(x, y, marker='o')
plt.xlabel("iteration")
plt.ylabel("mean deviation")
plt.title(
    f'simulated mean evaluation point deviations of {strategy}_{str(alpha)}')

plt.savefig(DIAGRAMM_DIR / f"diagramm_{strategy}_{str(alpha)}.png")
plt.show()


plt.close()