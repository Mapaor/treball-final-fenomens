from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Per cada L: (T, MCINI, MCD), amb els valors validats a 2.2 i 2.2b.
CONFIGURACIO = {
    16: [(0.8, 60, 5), (2.0, 40, 50), (2.269, 300, 500), (3.0, 30, 200), (8.0, 15, 20)],
    64: [(0.8, 400, 3), (2.0, 1200, 20), (2.269, 300, 500), (3.0, 10, 100), (8.0, 6, 10)],
    256: [(0.8, 2800, 2), (2.0, 7500, 6), (2.269, 300, 500), (3.0, 10, 30), (8.0, 4, 4)],
}
SEED = 54321
COLORS_L = {
    16: "#1f77b4",
    64: "#d62728",
    256: "#7f7f7f",
}

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsSeq"
OUTPUT_DIR = Path(__file__).resolve().parent


def carrega_dades(L: int, T: float, mcini: int, mcd: int) -> np.ndarray:
    """Llegeix E i M aplicant exactament els filtres de 2.2/2.2b."""
    filename = RESULTS_DIR / f"SIM-L{L}-TEMP{T:.3f}-SEED{SEED}_EM.seq"
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2), ndmin=2)
    except OSError as error:
        raise SystemExit(f"No s'ha pogut llegir {filename}: {error}") from error
    except ValueError as error:
        raise SystemExit(f"Format no vàlid a {filename}: {error}") from error

    # Igual que a 2.2: descarta el transitori MCINI i decima cada MCD mesures.
    data = data[data[:, 0] >= mcini][::mcd]
    if len(data) == 0:
        raise SystemExit(f"No queden mesures per L={L}, T={T:.3f} després del filtre.")
    return data


def calcula_magnituds(L: int, T: float, mcini: int, mcd: int) -> dict[str, float]:
    data = carrega_dades(L, T, mcini, mcd)
    energia = data[:, 1]
    magnetitzacio = data[:, 2]
    N = L * L

    mitjana_energia = np.mean(energia)
    mitjana_magnetitzacio = np.mean(magnetitzacio)
    return {
        "energia": mitjana_energia / N,
        "magnetitzacio": np.mean(np.abs(magnetitzacio)) / N,
        "capacitat": np.var(energia) / (N * T**2),
        "susceptibilitat": (np.mean(magnetitzacio**2) - mitjana_magnetitzacio**2) / (N * T),
    }


def main() -> None:
    magnituds = [
        ("energia", "Energia mitjana", r"$\langle\epsilon\rangle$"),
        ("magnetitzacio", "Mòdul de la magnetització mitjana", r"$\langle|m|\rangle$"),
        ("capacitat", "Capacitat calorífica", r"$c^*$"),
        ("susceptibilitat", "Susceptibilitat magnètica", r"$\chi^*$"),
    ]

    resultats: dict[int, dict[float, dict[str, float]]] = {}
    for L, configuracions in CONFIGURACIO.items():
        resultats[L] = {}
        for T, mcini, mcd in configuracions:
            resultats[L][T] = calcula_magnituds(L, T, mcini, mcd)
            print(f"L={L}, T={T:g}: MCINI={mcini}, MCD={mcd}, "
                  f"mesures={len(carrega_dades(L, T, mcini, mcd))}")

    temperatures = [item[0] for item in CONFIGURACIO[next(iter(CONFIGURACIO))]]
    for clau, titol, etiqueta_y in magnituds:
        fig, ax = plt.subplots(figsize=(8, 5.5))
        for L in CONFIGURACIO:
            valors = [resultats[L][T][clau] for T in temperatures]
            ax.plot(
                temperatures,
                valors,
                marker="o",
                linewidth=1.5,
                markersize=5,
                label=rf"$L={L}$",
                color=COLORS_L[L],
            )

        ax.set_xlabel("Temperatura $T$")
        ax.set_ylabel(etiqueta_y)
        ax.set_title(titol)
        ax.set_xticks(temperatures)
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend()
        fig.tight_layout()

        output = OUTPUT_DIR / f"{clau}_temperatura_SEED{SEED}.png"
        fig.savefig(output, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print(f"Gràfic desat a: {output}")


if __name__ == "__main__":
    main()
