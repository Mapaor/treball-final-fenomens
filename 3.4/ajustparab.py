


"""
Anàlisi termodinàmica del model d'Ising.

Genera quatre gràfics:
    1. ajuste_c.png       - Capacitat calorífica.
    2. ajuste_Xi.png      - Susceptibilitat magnètica.
    3. Tc_L.png           - Temperatura crítica obtinguda de c.
    4. escalado_nu.png    - Escalat logarítmic i càlcul de nu amb c.

Ajust parabòlic:
    f(T) = a*T² + b*T + d

Temperatura crítica:
    Tc = -b/(2*a)

Ajust lineal log-log:
    log|Tc(L)-Tc(teòrica)| = a*log(L) + b

Exponent crític:
    nu = -1/a
"""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


# ============================================================
# CONFIGURACIÓ
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "resultsLoop"

OUTPUT_DIR = Path(
    r"C:\Users\marti\OneDrive\Documentos\GitHub\treball-final-fenomens\3.4"
)

N_PUNTOS_AJUSTE = 7
TC_TEORICA = 2.269185

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAGNITUDES = (
    {
        "key": "capacidad",
        "filename": "ajuste_c",
        "title": "Capacitat calorífica",
        "ylabel": r"$c$",
    },
    {
        "key": "susceptibilidad",
        "filename": "ajuste_Xi",
        "title": "Susceptibilitat magnètica",
        "ylabel": r"$\Xi$",
    },
)


# ============================================================
# LECTURA DELS RESULTATS
# ============================================================

def carrega_resultats():

    files = sorted(RESULTS_DIR.glob("SIM-L*-TMIN*.res"))

    if not files:
        raise FileNotFoundError(
            f"No s'han trobat fitxers a {RESULTS_DIR}"
        )

    resultats = []

    for path in files:

        match = re.search(r"SIM-L(\d+)-TMIN", path.name)

        if not match:
            continue

        if path.stat().st_size == 0:
            continue

        try:
            data = np.loadtxt(path, ndmin=2)

        except (OSError, ValueError) as error:
            print(f"No es pot llegir {path.name}: {error}")
            continue

        if data.shape[1] < 7:
            print(f"Columnes insuficients a {path.name}")
            continue

        n_spins = data[:, 0]
        temperatura = data[:, 1]

        var_energia = data[:, 4]
        var_magnetitzacio = data[:, 6]

        L = int(match.group(1))

        if np.any(n_spins <= 0) or np.any(temperatura <= 0):
            continue

        if not np.allclose(n_spins, L**2):
            print(f"N no coincideix amb L² a {path.name}")
            continue

        # Capacitat calorífica
        capacidad = var_energia / (
            n_spins * temperatura**2
        )

        # Susceptibilitat magnètica
        susceptibilidad = var_magnetitzacio / (
            n_spins * temperatura
        )

        resultats.append({
            "L": L,
            "T": temperatura,
            "capacidad": capacidad,
            "susceptibilidad": susceptibilidad,
            "fitxer": path.name,
        })

    if not resultats:
        raise RuntimeError("No hi ha resultats vàlids.")

    return sorted(
        resultats,
        key=lambda r: (r["L"], r["fitxer"])
    )


# ============================================================
# AJUST PARABÒLIC
# ============================================================

def ajuste_parabolico(T, valores):

    ordre = np.argsort(T)

    T = T[ordre]
    valores = valores[ordre]

    # Eliminar temperatures repetides
    T_uniques, indexs = np.unique(T, return_index=True)
    valores_uniques = valores[indexs]

    T = T_uniques
    valores = valores_uniques

    if len(T) < 3:
        raise ValueError(
            "Calen almenys 3 temperatures."
        )

    # Localitzar el màxim experimental
    index_maxim = np.argmax(valores)

    # Seleccionar els punts al voltant del màxim
    n = min(N_PUNTOS_AJUSTE, len(T))

    inici = max(0, index_maxim - n // 2)
    final = inici + n

    if final > len(T):
        final = len(T)
        inici = final - n

    T_fit = T[inici:final]
    valores_fit = valores[inici:final]

    # Ajust: f(T) = a*T² + b*T + d
    a, b, d = np.polyfit(T_fit, valores_fit, 2)

    if a >= 0:
        raise ValueError(
            "L'ajust no presenta un màxim: a >= 0."
        )

    # Temperatura crítica
    Tc = -b / (2 * a)

    # Valor màxim de la paràbola
    valor_maxim = a * Tc**2 + b * Tc + d

    return {
        "a": a,
        "b": b,
        "d": d,
        "Tc": Tc,
        "maximo": valor_maxim,
        "T_fit": T_fit,
        "valores_fit": valores_fit,
        "T_min": T_fit.min(),
        "T_max": T_fit.max(),
    }


# ============================================================
# GRÀFICS DE CAPACITAT I SUSCEPTIBILITAT
# ============================================================

def genera_figures(resultats):

    temperatures_critiques = {
        "capacidad": [],
        "susceptibilidad": [],
    }

    for magnitud in MAGNITUDES:

        fig, ax = plt.subplots(figsize=(11, 7))

        print("\n" + "=" * 65)
        print(magnitud["title"])
        print("=" * 65)

        for resultat in resultats:

            L = resultat["L"]

            T = resultat["T"]
            valors = resultat[magnitud["key"]]

            ordre = np.argsort(T)
            T = T[ordre]
            valors = valors[ordre]

            try:
                ajust = ajuste_parabolico(T, valors)

            except ValueError as error:
                print(f"L={L}: {error}")
                continue

            a = ajust["a"]
            b = ajust["b"]
            d = ajust["d"]
            Tc = ajust["Tc"]
            vmax = ajust["maximo"]

            # Desar Tc per als gràfics posteriors
            temperatures_critiques[magnitud["key"]].append({
                "L": L,
                "Tc": Tc,
            })

            # Dades experimentals
            ax.plot(
                T,
                valors,
                marker="o",
                markersize=4,
                linewidth=1.2,
                label=rf"Dades $L={L}$"
            )

            # Corba ajustada
            T_suau = np.linspace(
                ajust["T_min"],
                ajust["T_max"],
                200
            )

            valors_suaus = (
                a * T_suau**2
                + b * T_suau
                + d
            )

            ax.plot(
                T_suau,
                valors_suaus,
                linestyle="--",
                linewidth=2,
                label=rf"Ajust $L={L}$"
            )

            # Màxim de la paràbola
            ax.scatter(
                Tc,
                vmax,
                marker="*",
                s=130,
                zorder=5
            )

            ax.axvline(
                Tc,
                linestyle=":",
                linewidth=1,
                alpha=0.7
            )

            # Paràmetres de l'ajust
            text = (
                rf"$L={L}$" "\n"
                rf"$a={a:.5g}$" "\n"
                rf"$b={b:.5g}$" "\n"
                rf"$d={d:.5g}$" "\n"
                rf"$T_c={Tc:.5f}$" "\n"
                rf"$f(T_c)={vmax:.5g}$"
            )

            ax.text(
                0.02,
                0.98 - 0.23 * len(ax.texts),
                text,
                transform=ax.transAxes,
                verticalalignment="top",
                fontsize=8,
                bbox=dict(
                    boxstyle="round",
                    facecolor="white",
                    alpha=0.8
                )
            )

            print(f"\nL = {L}")
            print(f"a = {a:.8g}")
            print(f"b = {b:.8g}")
            print(f"d = {d:.8g}")
            print(f"Tc = {Tc:.8f}")
            print(f"Màxim = {vmax:.8g}")

        ax.set_title(magnitud["title"])
        ax.set_xlabel(r"Temperatura, $T$")
        ax.set_ylabel(magnitud["ylabel"])

        ax.grid(True, linestyle="--", alpha=0.5)

        ax.legend(
            title="Simulació i ajust",
            frameon=True
        )

        fig.tight_layout()

        output_file = OUTPUT_DIR / (
            f"{magnitud['filename']}.png"
        )

        fig.savefig(
            output_file,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

        print(f"\nGràfic desat: {output_file}")

    return temperatures_critiques


# ============================================================
# GRÀFIC Tc(L): NOMÉS CAPACITAT CALORÍFICA
# ============================================================

def genera_grafica_Tc(temperatures_critiques):

    fig, ax = plt.subplots(figsize=(9, 6))

    # Només seleccionem les dades de capacitat calorífica
    dades_c = sorted(
        temperatures_critiques["capacidad"],
        key=lambda x: x["L"]
    )

    L_c = [r["L"] for r in dades_c]
    Tc_c = [r["Tc"] for r in dades_c]

    # Capacitat calorífica
    ax.plot(
        L_c,
        Tc_c,
        marker="o",
        markersize=8,
        linewidth=2,
        label=r"Capacitat calorífica $c$"
    )

    # Temperatura crítica teòrica
    ax.axhline(
        TC_TEORICA,
        color="black",
        linestyle="--",
        linewidth=1.8,
        label=rf"$T_c$ teòrica = {TC_TEORICA:.5f}"
    )

    # Etiquetes dels punts
    for L, Tc in zip(L_c, Tc_c):

        ax.annotate(
            f"{Tc:.5f}",
            (L, Tc),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

    ax.set_title(
        r"Temperatura crítica de la capacitat calorífica en funció de $L$"
    )

    ax.set_xlabel(r"Mida del sistema, $L$")
    ax.set_ylabel(r"Temperatura crítica, $T_c(L)$")

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(frameon=True)

    fig.tight_layout()

    output_file = OUTPUT_DIR / "Tc_L.png"

    fig.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nGràfic desat: {output_file}")


# ============================================================
# ESCALAT LOGARÍTMIC I CÀLCUL DE NU
# NOMÉS AMB LA CAPACITAT CALORÍFICA
# ============================================================

def genera_grafica_nu(temperatures_critiques):

    fig, ax = plt.subplots(figsize=(10, 7))

    # Només dades de capacitat calorífica
    dades = sorted(
        temperatures_critiques["capacidad"],
        key=lambda x: x["L"]
    )

    L = np.array(
        [r["L"] for r in dades],
        dtype=float
    )

    Tc = np.array(
        [r["Tc"] for r in dades],
        dtype=float
    )

    # Diferència respecte de la temperatura crítica teòrica
    diferencia = np.abs(Tc - TC_TEORICA)

    # Excloure L=48 i evitar diferències nul·les
    mascara = (L != 48) & (diferencia > 0)

    L = L[mascara]
    diferencia = diferencia[mascara]

    if len(L) < 3:

        print(
            "No hi ha prou dades per calcular nu i la seva incertesa."
        )

        plt.close(fig)
        return None

    # Transformació logarítmica
    x = np.log(L)
    y = np.log(diferencia)

    # Ajust lineal amb matriu de covariància
    parametres, cov = np.polyfit(
        x,
        y,
        1,
        cov=True
    )

    a, b = parametres

    # Incertesa de la pendent
    sigma_a = np.sqrt(cov[0, 0])

    # Exponent crític
    if a >= 0:

        nu = np.nan
        sigma_nu = np.nan

        print(
            "AVÍS: pendent positiva per a la capacitat calorífica."
        )

    else:

        nu = -1 / a

        # Propagació de la incertesa
        sigma_nu = sigma_a / a**2

    # Representació de les dades
    ax.scatter(
        x,
        y,
        marker="o",
        s=75,
        label=r"Capacitat calorífica $c$"
    )

    # Recta ajustada
    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit + b

    ax.plot(
        x_fit,
        y_fit,
        linestyle="--",
        linewidth=2,
        label=(
            rf"Ajust lineal: $a={a:.5f}\pm{sigma_a:.5f}$"
        )
    )

    # Etiquetes dels punts
    for xi, yi, Li in zip(x, y, L):

        ax.annotate(
            f"L={int(Li)}",
            (xi, yi),
            xytext=(5, 6),
            textcoords="offset points",
            fontsize=8
        )

    # Resultats per pantalla
    print("\n" + "=" * 60)
    print("ESCALAT: CAPACITAT CALORÍFICA")
    print("=" * 60)

    print(f"Pendent a = {a:.8f} ± {sigma_a:.8f}")
    print(f"Ordenada b = {b:.8f}")
    print(f"nu = {nu:.8f} ± {sigma_nu:.8f}")

    # Informació de nu a la gràfica
    text_nu = (
        fr"$\nu_c = {nu:.5f} \pm {sigma_nu:.5f}$"
        + "\n"
        + fr"Pendent $= {a:.5f} \pm {sigma_a:.5f}$"
    )

    ax.text(
        0.03,
        0.97,
        text_nu,
        transform=ax.transAxes,
        verticalalignment="top",
        fontsize=10,
        bbox=dict(
            boxstyle="round",
            facecolor="white",
            alpha=0.85
        )
    )

    ax.set_title(
        r"Escalat de la temperatura crítica i càlcul de $\nu$"
    )

    ax.set_xlabel(r"$\log(L)$")

    ax.set_ylabel(
        r"$\log|T_c(L)-T_c^{\mathrm{teòrica}}|$"
    )

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(frameon=True)

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_nu.png"

    fig.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"\nGràfic desat: {output_file}")

    return {
        "a": a,
        "sigma_a": sigma_a,
        "b": b,
        "nu": nu,
        "sigma_nu": sigma_nu,
    }


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    if N_PUNTOS_AJUSTE < 3:
        raise ValueError(
            "N_PUNTOS_AJUSTE ha de ser com a mínim 3."
        )

    resultats = carrega_resultats()

    print(
        f"Simulacions processades: {len(resultats)}"
    )

    print(
        "Dimensions L: "
        + ", ".join(
            str(r["L"]) for r in resultats
        )
    )

    # Generar els ajustos parabòlics i obtenir Tc
    temperatures_critiques = genera_figures(resultats)

    # Gràfic Tc(L): només capacitat calorífica
    genera_grafica_Tc(temperatures_critiques)

    # Gràfic log-log i càlcul de nu: només capacitat calorífica
    genera_grafica_nu(temperatures_critiques)


if __name__ == "__main__":
    main()
