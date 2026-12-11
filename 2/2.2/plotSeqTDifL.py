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
COLORS_L = {
    16: "#1f77b4",  # Blau estàndard
    64: "#d62728",  # Vermell estàndard
    256: "#7f7f7f", # Gris estàndard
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
    temperatures = [T for T, _, _ in CONFIGURACIO[next(iter(CONFIGURACIO))]]

    for T in temperatures:
        fig, (ax_energy, ax_magnetization) = plt.subplots(
            2, 1, figsize=(9, 8), sharex=True
        )

        for L, configuracions in CONFIGURACIO.items():
            match = next((item for item in configuracions if np.isclose(item[0], T)), None)
            if match is None:
                continue
            _, mcini, mcd = match
            data = carrega_dades(L, T, mcini, mcd)
            passes, energy, magnetization = data.T
            N = L * L
            label = rf"$L={L}$"
            ax_energy.plot(
                passes, energy / N, marker=".", markersize=3,
                linestyle="-", linewidth=0.8, label=label,
                color=COLORS_L[L],
            )
            ax_magnetization.plot(
                passes, magnetization / N, marker=".", markersize=3,
                linestyle="-", linewidth=0.8, label=label,
                color=COLORS_L[L],
            )

        ax_energy.set_ylabel(r"Energia $\epsilon=E/N$")
        ax_energy.set_ylim(-2.1, 0.1)
        ax_energy.grid(True, linestyle="--", alpha=0.6)
        ax_energy.legend(title="Mida")

        ax_magnetization.set_xlabel("Passes MC")
        ax_magnetization.set_ylabel(r"Magnetització $m=M/N$")
        ax_magnetization.set_ylim(-1.1, 1.1)
        ax_magnetization.grid(True, linestyle="--", alpha=0.6)
        ax_magnetization.legend(title="Mida")

        fig.suptitle(f"Evolució de l'energia i la magnetització — T={T:g}, SEED={SEED}")
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        temp_str = f"{T:.3f}".replace(".", "_")
        output = OUTPUT_DIR / f"plotSeq_T{temp_str}_LdifL_SEED{SEED}.png"
        fig.savefig(output, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
