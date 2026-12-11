"""Càlcul de la derivada d(<E>/N)/dT i estimació de T_c de les simulacions IsingLoop.

Calcula numèricament c_deriv = d<e>/dT a partir dels fitxers SIM-L*-TMIN*.res
de resultsLoop, n'identifica el màxim (i la temperatura crítica associada T_c)
per a cada mida L, i genera una figura amb les corbes i els màxims marcats.
"""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


# Columnes dels fitxers IsingLoop:
# N, T, nombre_de_mesures, <E>, Var(E), <|M|>, Var(|M|), <M>, Var(M), NCHAIN
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsLoop"
OUTPUT_DIR = Path(__file__).resolve().parent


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

        if data.shape[1] < 4:
            print(
                f"Ignoro {path.name}: esperava com a mínim 4 columnes, "
                f"però n'he trobat {data.shape[1]}."
            )
            continue

        n_spins = data[:, 0]
        temperature = data[:, 1]
        mean_energy = data[:, 3]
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

        ordre = np.argsort(temperature)
        temperatures = temperature[ordre]
        energia = (mean_energy / n_spins)[ordre]

        if len(temperatures) < 2:
            print(f"Ignoro {path.name}: calen com a mínim 2 temperatures per derivar.")
            continue
        if np.any(np.diff(temperatures) <= 0):
            print(
                f"Ignoro {path.name}: hi ha temperatures duplicades; "
                "cal una malla estrictament creixent per derivar."
            )
            continue

        resultats.append(
            {
                "L": L,
                "Tin": float(temperatures[0]),
                "Tout": float(temperatures[-1]),
                "T": temperatures,
                "energia": energia,
                "fitxer": path.name,
            }
        )

    if not resultats:
        raise RuntimeError("No s'ha pogut llegir cap fitxer de resultats vàlid.")

    return sorted(resultats, key=lambda resultat: (resultat["L"], resultat["fitxer"]))


def calcula_derivada_i_tc(resultats):
    """Calcula d(<E>/N)/dT i troba el màxim i la T_c per a cada simulació."""
    analitzats = []
    for resultat in resultats:
        temperatures = resultat["T"]
        energia = resultat["energia"]

        # Diferències finites de 2n ordre (suporta malles de T no uniformes)
        edge_order = 2 if len(temperatures) >= 3 else 1
        derivada = np.gradient(energia, temperatures, edge_order=edge_order)

        idx_max = int(np.argmax(derivada))
        derivada_max = float(derivada[idx_max])
        t_critica = float(temperatures[idx_max])

        analitzats.append(
            {
                **resultat,
                "derivada": derivada,
                "derivada_max": derivada_max,
                "Tc": t_critica,
            }
        )

    return analitzats


def genera_figura(resultats):
    tin = min(r["Tin"] for r in resultats)
    tout = max(r["Tout"] for r in resultats)
    mides = sorted({r["L"] for r in resultats})
    l_text = "-".join(str(L) for L in mides)

    fig, ax = plt.subplots(figsize=(8, 5.5))

    for resultat in resultats:
        (linia,) = ax.plot(
            resultat["T"],
            resultat["derivada"],
            marker="o",
            markersize=4,
            linewidth=1.5,
            label=rf"$L={resultat['L']}$ ($T_c \approx {resultat['Tc']:.3f}$)",
        )
        ax.plot(
            resultat["Tc"],
            resultat["derivada_max"],
            marker="*",
            markersize=11,
            color=linia.get_color(),
            markeredgecolor="black",
            markeredgewidth=0.6,
            zorder=5,
        )

    ax.set_title(r"Derivada numèrica de l'energia mitjana per espín")
    ax.set_xlabel("Temperatura, $T$")
    ax.set_ylabel(r"$\mathrm{d}(\langle E\rangle / N) / \mathrm{d}T$")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(title="Mida del sistema", frameon=True)
    fig.tight_layout()

    filename = f"de_dT_Tin{tin:.3f}_Tout{tout:.3f}_L{l_text}.png"
    output_file = OUTPUT_DIR / filename
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Figura desada: {output_file}")


def main():
    resultats = carrega_resultats()
    analitzats = calcula_derivada_i_tc(resultats)

    print(f"Simulacions processades: {len(analitzats)}")
    print(f"{'L':>5} | {'max d<e>/dT':>12} | {'T_c(L)':>10} | Fitxer")
    print("-" * 58)
    for r in analitzats:
        print(
            f"{r['L']:>5d} | {r['derivada_max']:>12.5f} | "
            f"{r['Tc']:>10.5f} | {r['fitxer']}"
        )

    genera_figura(analitzats)

    # Retorna els màxims i les T_c estimades per si s'importa com a mòdul
    return [
        {
            "L": r["L"],
            "derivada_max": r["derivada_max"],
            "Tc": r["Tc"],
            "fitxer": r["fitxer"],
        }
        for r in analitzats
    ]


if __name__ == "__main__":
    main()