from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Paràmetres de la simulació
T = 2.0
L = 256
SEED = 54321
MCINI = 7500
MCD = 6
# Opcions: "ambdues", "energia" o "magnetitzacio".
MAGNITUD = "energia"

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

    passes, energy, magnetization = data.T
    observables = {
        "energia": ("Energia", energy),
        "magnetitzacio": ("Magnetització", magnetization),
    }
    if MAGNITUD == "ambdues":
        observables_to_plot = list(observables.values())
    elif MAGNITUD in observables:
        observables_to_plot = [observables[MAGNITUD]]
    else:
        raise ValueError(
            'MAGNITUD ha de ser "ambdues", "energia" o "magnetitzacio".'
        )

    acf_curves = []
    for label, values in observables_to_plot:
        try:
            acf_curves.append((label, acf(values)))
        except ValueError as error:
            raise SystemExit(f"No es pot calcular l'ACF per {label}: {error}") from error
    lags = np.arange(len(data)) * MCD

    statistics_output = OUTPUT_DIR / f"estadistica_L{L}_T{T:.3f}_SEED{SEED}.txt"
    with statistics_output.open("w", encoding="utf-8") as file:
        file.write(f"Fitxer: {filename.name}\n")
        file.write(f"T={T}, L={L}, SEED={SEED}, MCINI={MCINI}, MCD={MCD}\n")
        file.write(f"Nombre de mesures: {len(data)}\n")
        file.write(f"Passes seleccionades: {passes[0]:g} - {passes[-1]:g}\n\n")
        for name, values in (("Energia total E", energy), ("Magnetització total M", magnetization)):
            file.write(f"{name}\n")
            file.write(f"  Mitjana <A> = {np.mean(values):.12g}\n")
            file.write(f"  Variància sigma_A^2 = {np.var(values):.12g}\n\n")
    print(f"Estadística desada a: {statistics_output}")

    fig, axes = plt.subplots(
        len(acf_curves), 1,
        figsize=(8, 4 * len(acf_curves)),
        sharex=True,
        squeeze=False,
    )
    axes = axes[:, 0]
    for axis, (label, values) in zip(axes, acf_curves):
        axis.plot(lags, values, marker=".", markersize=4, linewidth=1)
        axis.axhline(1 / np.e, color="tab:red", linestyle="--", linewidth=1, label=r"$1/e$")
        axis.axhline(0, color="black", linewidth=0.7)
        axis.set_ylabel(f"ACF {label}")
        axis.set_ylim(-0.6, 1.1)
        axis.set_yticks([-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
        axis.grid(True, linestyle="--", alpha=0.5)
        axis.legend()

    axes[-1].set_xlabel(r"Retard $k$ (passes MC)")
    fig.suptitle(
        f"Autocorrelació — L={L}, T={T:.3f}, SEED={SEED}\n"
        f"MCINI={MCINI}, MCD={MCD}"
    )
    fig.tight_layout(rect=(0, 0, 1, 0.91))

    selection_suffix = "" if MAGNITUD == "ambdues" else f"_{MAGNITUD}"
    output = OUTPUT_DIR / (
        f"acf_L{L}_T{T:.3f}_SEED{SEED}{selection_suffix}.png"
    )
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
