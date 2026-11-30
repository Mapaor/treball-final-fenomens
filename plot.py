import numpy as np
import matplotlib.pyplot as plt

# Optional: Enable LaTeX rendering for standard physics typography
plt.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman"],
    "axes.labelsize": 12,
    "font.size": 12,
    "legend.fontsize": 10,
})

# Carrego les dades amb np.load
filename = 'resultsLoop/SIM-L64-TEMP1.000_EM.seq'

try:
    # Columnes: 1:N, 2:T*, 3:m, 4:<E>, 5:Var(E), 6:<M>, 7:Var(M)
    # Fem servir usecols per agafar certes columnes (index 0 es la primera columna)
    P, E, Mag, N  = np.loadtxt(
        filename, 
        usecols=(1, 2, 3, 4), 
        unpack=True #converteix les columnes seleccionades en llistes np.array
    )
except OSError:
    print(f"Error: File {filename} not found. Ensure the path is correct.")

# Opero amb columnes
N = 64 * 64  # System size

# Faig els grafics
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 8), sharex=True)

# Top subplot: Susceptibilitat
ax1.plot(P, E/N, marker='o', markersize=4, linestyle='None', color='blue', label=r'$ \epsilon$')
ax1.set_ylabel(r'Energia $ \epsilon$')
ax1.set_xlabel(r'Passes')
ax1.grid(True, linestyle='--', alpha=0.6)
ax1.legend()

# Bottom subplot: Heat Capacity
ax2.plot(P, Mag, marker='s', markersize=4, linestyle='None', color='red', label=r'$m$')
# Highlight the critical temperature Tc for the 2D Ising model
ax2.set_xlabel(r'Passes')
ax2.set_ylabel(r'Magnetització $m$')
ax2.grid(True, linestyle='--', alpha=0.6)
ax2.legend()

# 4. Finalize and save
plt.tight_layout() # Prevents labels from overlapping
plt.savefig('Ising_CvX.png', dpi=300, bbox_inches='tight')
