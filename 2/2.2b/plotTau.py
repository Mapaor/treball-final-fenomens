from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Per cada L: (T, MCINI, MCD), segons els paràmetres utilitzats a 2.2b.
CONFIGURACIO = {
    16: [(0.8, 60, 5), (2.0, 40, 50), (2.269, 300, 500), (3.0, 30, 200), (8.0, 15, 20)],
    64: [(0.8, 400, 3), (2.0, 1200, 20), (2.269, 300, 500), (3.0, 10, 100), (8.0, 6, 10)],
    256: [(0.8, 2800, 2), (2.0, 7500, 6), (2.269, 300, 500), (3.0, 10, 30), (8.0, 4, 4)],
}
SEED = 54321
# Tria "energia" o "magnetitzacio".
MAGNITUD = "magnetitzacio"

COLORS_T = {
    0.8: "#1f77b4",
    2.0: "#d62728",
    2.269: "#8c564b",
    3.0: "#7f7f7f",
    8.0: "#17becf",
}
COLORS_L = {16: "#1f77b4", 64: "#d62728", 256: "#7f7f7f"}

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsSeq"
OUTPUT_DIR = Path(__file__).resolve().parent


def acf(values: np.ndarray) -> np.ndarray:
    """Calcula l'ACF no esbiaixada normalitzada per la variància de la mostra."""
    centered = values - np.mean(values)
    variance = np.mean(centered**2)
    if variance == 0:
        raise ValueError("variància zero")

    n = len(centered)
    fft_size = 1 << (2 * n - 1).bit_length()
    spectrum = np.fft.rfft(centered, n=fft_size)
    correlation_sum = np.fft.irfft(spectrum * np.conjugate(spectrum), n=fft_size)[:n]
    return correlation_sum / ((n - np.arange(n)) * variance)


def calcula_tau(L: int, T: float, mcini: int, mcd: int) -> float:
    filename = RESULTS_DIR / f"SIM-L{L}-TEMP{T:.3f}-SEED{SEED}_EM.seq"
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2), ndmin=2)
    except OSError as error:
        raise SystemExit(f"No s'ha pogut llegir {filename}: {error}") from error
    except ValueError as error:
        raise SystemExit(f"Format de dades no vàlid a {filename}: {error}") from error

    data = data[data[:, 0] >= mcini][::mcd]
    if len(data) < 2:
        print(f"Avís: no hi ha prou mesures per L={L}, T={T:g}; tau no definit.")
        return np.nan

    column = 1 if MAGNITUD == "energia" else 2
    try:
        correlation = acf(data[:, column])
    except ValueError:
        print(f"Avís: variància zero per L={L}, T={T:g}; tau no definit.")
        return np.nan

    crossing = np.flatnonzero(correlation < 1 / np.e)
    if crossing.size == 0:
        print(f"Avís: l'ACF no baixa de 1/e per L={L}, T={T:g}; tau no definit.")
        return np.nan

    return float(crossing[0] * mcd)


def main() -> None:
    if MAGNITUD not in {"energia", "magnetitzacio"}:
        raise ValueError('MAGNITUD ha de ser "energia" o "magnetitzacio".')

    temperatures = [item[0] for item in CONFIGURACIO[next(iter(CONFIGURACIO))]]
    tau_by_L = {
        L: {
            T: calcula_tau(L, T, mcini, mcd)
            for T, mcini, mcd in configuracions
        }
        for L, configuracions in CONFIGURACIO.items()
    }
    taus_by_T = {
        T: {L: tau_by_L[L][T] for L in CONFIGURACIO}
        for T in temperatures
    }

    fig, axis = plt.subplots(figsize=(8, 6))
    for L, tau_values in tau_by_L.items():
        values = np.array([tau_values[T] for T in temperatures])
        if np.any(np.isfinite(values)):
            axis.plot(
                temperatures, values, marker="o", linewidth=1.5,
                color=COLORS_L[L], label=rf"$L={L}$",
            )
    axis.set_xlabel("Temperatura $T$")
    axis.set_ylabel(r"Temps característic $\tau$ (passes MC)")
    axis.set_title(rf"$\tau$ en funció de $T$ — {MAGNITUD}")
    axis.grid(True, linestyle="--", alpha=0.6)
    axis.legend(title="Mida")
    fig.tight_layout()
    output = OUTPUT_DIR / f"tau_vs_T_{MAGNITUD}_SEED{SEED}.png"
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output}")

    system_sizes = np.array([L * L for L in CONFIGURACIO])
    fig, axis = plt.subplots(figsize=(8, 6))
    for T, tau_values in taus_by_T.items():
        values = np.array([tau_values[L] for L in CONFIGURACIO])
        if np.any(np.isfinite(values)):
            axis.plot(
                system_sizes, values, marker="o", linewidth=1.5,
                color=COLORS_T[T], label=rf"$T={T:g}$",
            )
    axis.set_xscale("log")
    axis.set_xticks(system_sizes, labels=[str(N) for N in system_sizes])
    axis.set_xlabel(r"Mida del sistema $N=L^2$")
    axis.set_ylabel(r"Temps característic $\tau$ (passes MC)")
    axis.set_title(rf"$\tau$ en funció de $N$ — {MAGNITUD}")
    axis.grid(True, linestyle="--", alpha=0.6)
    axis.legend(title="Temperatura")
    fig.tight_layout()
    output = OUTPUT_DIR / f"tau_vs_N_{MAGNITUD}_SEED{SEED}.png"
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
