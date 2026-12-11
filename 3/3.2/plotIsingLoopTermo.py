"""Plot de les magnituds termodinàmiques de les simulacions IsingLoop.

Genera quatre figures independents per a l'exercici 3.2, amb una corba
per mida L, a partir dels fitxers SIM-L*-TMIN*.res de resultsLoop.
"""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


# Columnes dels fitxers IsingLoop:
# N, T, nombre_de_mesures, <E>, Var(E), <|M|>, Var(|M|), <M>, Var(M), NCHAIN
# Var(M) és la mitjana de les variàncies calculades separadament per cadena.
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsLoop"
OUTPUT_DIR = Path(__file__).resolve().parent


MAGNITUDS = (
    {
        "key": "energia",
        "filename": "e",
        "title": "Energia mitjana",
        "ylabel": r"$\langle e\rangle$",
        "column": "energia",
    },
    {
        "key": "magnetitzacio",
        "filename": "m",
        "title": "Mòdul de la magnetització mitjana",
        "ylabel": r"$\langle |m|\rangle$",
        "column": "magnetitzacio",
    },
    {
        "key": "capacitat",
        "filename": "c",
        "title": "Capacitat calorífica",
        "ylabel": r"$c$",
        "column": "capacitat",
    },
    {
        "key": "susceptibilitat",
        "filename": "chi",
        "title": "Susceptibilitat magnètica",
        "ylabel": r"$\chi_{|M|}$",
        "column": "susceptibilitat",
    },
)


def carrega_resultats():
    files = sorted(RESULTS_DIR.glob("SIM-L*-TMIN*.res"))
    if not files:
        raise FileNotFoundError(
            f"No s'han trobat fitxers SIM-L*-TMIN*.res a {RESULTS_DIR}. "
            "Comprova que IsingLoop s'hagi executat i que els resultats "
            "tinguin el format de nom actual."
        )

    resultats = []
    for path in files:
        match = re.search(r"SIM-L(\d+)-TMIN", path.name)
        if not match:
            print(f"Ignoro el fitxer amb nom no reconegut: {path.name}")
            continue

        if path.stat().st_size == 0:
            print(f"Ignoro {path.name}: el fitxer és buit.")
            continue

        try:
            data = np.loadtxt(path, ndmin=2)
        except (OSError, ValueError) as error:
            print(f"No puc llegir {path.name}: {error}")
            continue


        if data.shape[1] < 7:
            print(
                f"Ignoro {path.name}: esperava com a mínim 7 columnes, "
                f"però n'he trobat {data.shape[1]}."
            )
            continue

        n_spins = data[:, 0]
        temperature = data[:, 1]
        mean_energy = data[:, 3]
        var_energy = data[:, 4]
        mean_abs_magnetization = data[:, 5]
        var_abs_magnetization = data[:, 6]
        L = int(match.group(1))

        if np.any(n_spins <= 0) or np.any(temperature <= 0):
            print(f"Ignoro {path.name}: N i T han de ser positius.")
            continue
        if not np.allclose(n_spins, L**2):
            print(
                f"Ignoro {path.name}: N no coincideix amb L²={L**2}. "
                "Comprova que el nom del fitxer i les dades corresponguin."
            )
            continue

        # c = Var(E)/(N T²), chi_|M| = Var(|M|)/(N T).

        resultats.append(
            {
                "L": L,
                "Tin": float(np.min(temperature)),
                "Tout": float(np.max(temperature)),
                "T": temperature,
                "energia": mean_energy / n_spins,
                "magnetitzacio": mean_abs_magnetization / n_spins,
                "capacitat": var_energy / (n_spins * temperature**2),
                "susceptibilitat": var_abs_magnetization / (n_spins * temperature),
                "fitxer": path.name,
            }
        )

    if not resultats:
        raise RuntimeError("No s'ha pogut llegir cap fitxer de resultats vàlid.")

    return sorted(resultats, key=lambda resultat: (resultat["L"], resultat["fitxer"]))


def genera_figures(resultats):
    # Les simulations poden cobrir intervals diferents segons L. El nom
    # indica l'envolupant de tots els intervals realment mostrejats.
    tin = min(r["Tin"] for r in resultats)
    tout = max(r["Tout"] for r in resultats)
    mides = sorted({r["L"] for r in resultats})
    l_text = "-".join(str(L) for L in mides)

    for magnitud in MAGNITUDS:
        fig, ax = plt.subplots(figsize=(8, 5.5))

        for resultat in resultats:
            ordre = np.argsort(resultat["T"])
            temperatures = resultat["T"][ordre]
            valors = resultat[magnitud["column"]][ordre]
            ax.plot(
                temperatures,
                valors,
                marker="o",
                markersize=4,
                linewidth=1.5,
                label=rf"$L={resultat['L']}$",
            )

        ax.set_title(magnitud["title"])
        ax.set_xlabel("Temperatura, $T$")
        ax.set_ylabel(magnitud["ylabel"])
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(title="Mida del sistema", frameon=True)
        fig.tight_layout()

        filename = (
            f"{magnitud['filename']}_Tin{tin:.3f}_Tout{tout:.3f}_L{l_text}.png"
        )
        output_file = OUTPUT_DIR / filename
        fig.savefig(output_file, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print(f"Figura desada: {output_file}")


def main():
    resultats = carrega_resultats()
    print(f"Simulacions processades: {len(resultats)}")
    print("Mides L: " + ", ".join(str(r["L"]) for r in resultats))
    genera_figures(resultats)


if __name__ == "__main__":
    main()
