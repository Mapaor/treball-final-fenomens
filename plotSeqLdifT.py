# Objectiu: modificar aquest gràfic perque mostri per una sola L les corbes per diferents T

# A continuació el script per una sola L i T
import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist
from matplotlib.offsetbox import AnchoredOffsetbox, HPacker, TextArea

# Optional: Enable LaTeX rendering for standard physics typography
plt.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman"],
    "axes.labelsize": 12,
    "font.size": 12,
    "legend.fontsize": 10,
})


# Inputs (L, T i seed)
parser = argparse.ArgumentParser()
parser.add_argument("L", type=int)
parser.add_argument("temp", type=float)
parser.add_argument("seed", type=int)
parser.add_argument("--hide-seed", action="store_true")
args = parser.parse_args()
L = args.L
temp = args.temp
seed = args.seed

# Carrego les dades (els resultats de IsingSeq)
filename = f'resultsSeq/SIM-L{L}-TEMP{temp:.3f}-SEED{seed}_EM.seq'

try:
    # Fem servir usecols per agafar certes columnes (index 0 es la primera columna)
    P, E, Mag, N  = np.loadtxt(
        filename,
        usecols=(0, 1, 2, 3),
        unpack=True #converteix les columnes seleccionades en llistes np.array
    )
except OSError as error:
    parser.error(f"No s'ha pogut llegir {filename}: {error}")

# Opero amb columnes
N = L * L  # System size

# Faig els grafics
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 8), sharex=True)
title_children: list[Artist] = [
    TextArea(rf'$L = {L},\ T = {temp:.3f}$', textprops={"fontsize": 14})
]
if not args.hide_seed:
    title_children.append(
        TextArea(f", SEED = {seed}", textprops={"fontsize": 14, "color": "gray"})
    )
title_parts = HPacker(
    children=title_children,
    align="center",
    pad=0,
    sep=0,
)
fig.add_artist(
    AnchoredOffsetbox(
        loc="upper center",
        child=title_parts,
        pad=0,
        frameon=False,
        bbox_to_anchor=(0.5, 0.99),
        bbox_transform=fig.transFigure,
        borderpad=0,
    )
)

# Top subplot: Susceptibilitat
ax1.plot(P, E/N, marker='o', markersize=0.23, linestyle='None', color='blue')
ax1.set_ylabel(r'Energia $ \epsilon$')
ax1.set_xlabel(r'Passes')
ax1.set_ylim(-2.1, 0.1)
ax1.grid(True, linestyle='--', alpha=0.6)

# Bottom subplot: Heat Capacity
ax2.plot(P, Mag/N, marker='s', markersize=0.23, linestyle='None', color='red')
# Highlight the critical temperature Tc for the 2D Ising model
ax2.set_xlabel(r'Passes')
ax2.set_ylabel(r'Magnetització $m$')
ax2.set_ylim(-1.1, 1.1)
ax2.grid(True, linestyle='--', alpha=0.6)

# 4. Finalize and save
plt.tight_layout(rect=(0, 0, 1, 0.95)) # Leaves a small margin above the title
temp_str = f'{temp:.3f}'.replace('.', '_')
plt.savefig(f'1.1/epsilon_m_L{L}_T{temp_str}_SEED{seed}.png', dpi=300, bbox_inches='tight')
