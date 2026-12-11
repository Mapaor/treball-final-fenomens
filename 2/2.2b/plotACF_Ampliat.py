from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Paràmetres de la simulació (edita'ls per al cas que vulguis analitzar).
T = 2.0
L = 64
SEED = 54321
MCINI = 1200
MCD = 20
K_IN = 0
K_OUT = 40

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsSeq"
OUTPUT_DIR = Path(__file__).resolve().parent


def acf(values: np.ndarray) -> np.ndarray:
    """Calcula l'ACF normalitzada amb la variància de tota la seqüència."""
    centered = values - np.mean(values)
    variance = np.mean(centered**2)
    if variance == 0:
        raise ValueError("No es pot calcular l'ACF d'una seqüència de variància zero.")

    n = len(values)
    return np.array([
        np.dot(centered[: n - lag], centered[lag:]) / ((n - lag) * variance)
        for lag in range(n)
    ])


def main() -> None:
    if MCINI < 0 or MCD <= 0:
        raise ValueError("MCINI ha de ser no negatiu i MCD ha de ser positiu.")
    if K_IN < 0 or (K_OUT is not None and K_OUT <= K_IN):
        raise ValueError("Cal que 0 <= K_IN < K_OUT (o K_OUT=None).")

    filename = RESULTS_DIR / f"SIM-L{L}-TEMP{T:.3f}-SEED{SEED}_EM.seq"
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2), ndmin=2)
    except OSError as error:
        raise SystemExit(f"No s'ha pogut llegir {filename}: {error}") from error
    except ValueError as error:
        raise SystemExit(f"Format de dades no vàlid a {filename}: {error}") from error

    data = data[data[:, 0] >= MCINI][::MCD]
    if len(data) < 2:
        raise SystemExit("Calen almenys dues mesures després del filtre per calcular l'ACF.")

    _, energy, magnetization = data.T
    energy_acf = acf(energy)
    magnetization_acf = acf(magnetization)
    lags = np.arange(len(data)) * MCD
    k_max = lags[-1] if K_OUT is None else min(K_OUT, lags[-1])
    selected_lags = (lags >= K_IN) & (lags <= k_max)
    if not np.any(selected_lags):
        raise SystemExit(
            f"El rang k=[{K_IN}, {K_OUT}] no inclou cap retard disponible "
            f"(màxim k={lags[-1]:g})."
        )


    fig, axes = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for axis, values, label in zip(
        axes,
        (energy_acf, magnetization_acf),
        ("Energia", "Magnetització"),
    ):
        axis.plot(
            lags[selected_lags], values[selected_lags],
            marker=".", markersize=4, linewidth=1,
        )
        axis.axhline(1 / np.e, color="tab:red", linestyle="--", linewidth=1, label=r"$1/e$")
        axis.axhline(0, color="black", linewidth=0.7)
        axis.set_ylabel(f"ACF {label}")
        axis.set_ylim(-0.6, 1.1)
        axis.set_yticks([-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
        axis.grid(True, linestyle="--", alpha=0.5)
        axis.legend()

    axes[-1].set_xlim(K_IN, k_max)
    axes[-1].set_xlabel(r"Retard $k$ (passes MC)")
    fig.suptitle(
        f"Autocorrelació — L={L}, T={T:.3f}, SEED={SEED}, "
        f"k={K_IN:g}–{k_max:g}"
    )
    fig.tight_layout(rect=(0, 0, 1, 0.92))

    k_out_filename = f"{K_OUT:g}" if K_OUT is not None else "max"
    output = OUTPUT_DIR / (
        f"acf_L{L}_T{T:.3f}_KIN{K_IN:g}_KOUT{k_out_filename}_SEED{SEED}.png"
    )
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
