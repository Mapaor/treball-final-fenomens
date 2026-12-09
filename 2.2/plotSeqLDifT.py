from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Per cada L: (T, MCINI, MCD), seguint els paràmetres de 2.2b.
CONFIGURACIO = {
    16: [(0.8, 60, 5), (2.0, 40, 50), (2.269, 300, 500), (3.0, 30, 200), (8.0, 15, 20)],
    64: [(0.8, 400, 3), (2.0, 1200, 20), (2.269, 300, 500), (3.0, 10, 100), (8.0, 6, 10)],
    256: [(0.8, 2800, 2), (2.0, 7500, 6), (2.269, 300, 500), (3.0, 10, 30), (8.0, 4, 4)],
}
SEED = 54321
COLORS_T = {
    0.8: "#1f77b4",   # Blau estàndard
    2.0: "#d62728",   # Vermell estàndard
    2.269: "#8c564b", # Marró estàndard
    3.0: "#7f7f7f",   # Gris estàndard
    8.0: "#17becf",   # Cian estàndard
}

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsSeq"
OUTPUT_DIR = Path(__file__).resolve().parent


def carrega_dades(L: int, T: float, mcini: int, mcd: int):
    filename = RESULTS_DIR / f"SIM-L{L}-TEMP{T:.3f}-SEED{SEED}_EM.seq"
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2), ndmin=2)
    except OSError as error:
        raise SystemExit(f"No s'ha pogut llegir {filename}: {error}") from error
    except ValueError as error:
        raise SystemExit(f"Format no vàlid a {filename}: {error}") from error

    data = data[data[:, 0] >= mcini][::mcd]
    if len(data) == 0:
        raise SystemExit(f"No queden mesures per L={L}, T={T:.3f}.")
    return data


def main() -> None:
    for L, temperatures in CONFIGURACIO.items():
        fig, (ax_energy, ax_magnetization) = plt.subplots(
            2, 1, figsize=(9, 8), sharex=True
        )
        N = L * L

        for T, mcini, mcd in temperatures:
            data = carrega_dades(L, T, mcini, mcd)
            passes, energy, magnetization = data.T
            label = rf"$T={T:g}$"
            ax_energy.plot(
                passes, energy / N, marker=".", markersize=3,
                linestyle="-", linewidth=0.8, label=label,
                color=COLORS_T[T],
            )
            ax_magnetization.plot(
                passes, magnetization / N, marker=".", markersize=3,
                linestyle="-", linewidth=0.8, label=label,
                color=COLORS_T[T],
            )

        ax_energy.set_ylabel(r"Energia $\epsilon=E/N$")
        ax_energy.set_ylim(-2.1, 0.1)
        ax_energy.grid(True, linestyle="--", alpha=0.6)
        handles, labels = ax_energy.get_legend_handles_labels()
        ax_energy.legend(handles[::-1], labels[::-1], title="Temperatura")

        ax_magnetization.set_xlabel("Passes MC")
        ax_magnetization.set_ylabel(r"Magnetització $m=M/N$")
        ax_magnetization.set_ylim(-1.1, 1.1)
        ax_magnetization.grid(True, linestyle="--", alpha=0.6)
        handles, labels = ax_magnetization.get_legend_handles_labels()
        ax_magnetization.legend(handles[::-1], labels[::-1], title="Temperatura")

        fig.suptitle(f"Evolució de l'energia i la magnetització — L={L}, SEED={SEED}")
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        output = OUTPUT_DIR / f"plotSeq_L{L}_TdifT_SEED{SEED}.png"
        fig.savefig(output, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
