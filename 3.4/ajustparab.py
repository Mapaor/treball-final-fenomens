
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

# Dimensions excloses dels ajustos d'escalat
L_EXCLOSOS = []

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

    fitxers = sorted(RESULTS_DIR.glob("SIM-L*-TMIN*.res"))

    if not fitxers:
        raise FileNotFoundError(
            f"No s'han trobat fitxers a {RESULTS_DIR}"
        )

    resultats = []

    for path in fitxers:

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

        # Columnes dels fitxers .res
        n_spins = data[:, 0]
        temperatura = data[:, 1]

        magnetitzacio_abs = data[:, 5]
        var_energia = data[:, 4]
        var_magnetitzacio = data[:, 6]

        L = int(match.group(1))

        if np.any(n_spins <= 0) or np.any(temperatura <= 0):
            continue

        if not np.allclose(n_spins, L**2):
            print(f"N no coincideix amb L² a {path.name}")
            continue

        # Magnetització mitjana absoluta per espín
        magnetitzacio = magnetitzacio_abs / n_spins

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
            "magnetitzacio": magnetitzacio,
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

def ajuste_parabolico(T, valors):

    ordre = np.argsort(T)

    T = T[ordre]
    valors = valors[ordre]

    # Eliminar temperatures repetides
    T_uniques, indexs = np.unique(T, return_index=True)
    valors_uniques = valors[indexs]

    T = T_uniques
    valors = valors_uniques

    if len(T) < 3:
        raise ValueError(
            "Calen almenys 3 temperatures."
        )

    # Localitzar el màxim experimental
    index_maxim = np.argmax(valors)

    # Seleccionar els punts al voltant del màxim
    n = min(N_PUNTOS_AJUSTE, len(T))

    inici = max(0, index_maxim - n // 2)
    final = inici + n

    if final > len(T):
        final = len(T)
        inici = final - n

    T_fit = T[inici:final]
    valors_fit = valors[inici:final]

    # Ajust: f(T) = a*T² + b*T + d
    a, b, d = np.polyfit(T_fit, valors_fit, 2)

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
        "valores_fit": valors_fit,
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

        fig, ax = plt.subplots(figsize=(12, 7))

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

            temperatures_critiques[magnitud["key"]].append({
                "L": L,
                "Tc": Tc,
                "maximo": vmax,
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
            loc="upper left",
            frameon=True,
            fontsize=8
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
# GRÀFIC Tc(L)
# CAPACITAT CALORÍFICA I SUSCEPTIBILITAT
# ============================================================

def genera_grafica_Tc(temperatures_critiques):

    fig, ax = plt.subplots(figsize=(9, 6))

    configuracions = [
        {
            "key": "capacidad",
            "label": r"Capacitat calorífica $c$",
            "marker": "o",
            "offset": 9,
        },
        {
            "key": "susceptibilidad",
            "label": r"Susceptibilitat $\Xi$",
            "marker": "s",
            "offset": -13,
        },
    ]

    for configuracio in configuracions:

        dades = sorted(
            temperatures_critiques[configuracio["key"]],
            key=lambda x: x["L"]
        )

        L = np.array([r["L"] for r in dades])
        Tc = np.array([r["Tc"] for r in dades])

        ax.plot(
            L,
            Tc,
            marker=configuracio["marker"],
            markersize=8,
            linewidth=2,
            label=configuracio["label"]
        )

        for Li, Tci in zip(L, Tc):

            ax.annotate(
                f"{Tci:.5f}",
                (Li, Tci),
                xytext=(0, configuracio["offset"]),
                textcoords="offset points",
                ha="center",
                fontsize=8
            )

    ax.axhline(
        TC_TEORICA,
        color="black",
        linestyle="--",
        linewidth=1.8,
        label=rf"$T_c$ teòrica = {TC_TEORICA:.5f}"
    )

    ax.set_title(
        r"Temperatura crítica en funció de $L$"
    )

    ax.set_xlabel(r"Mida del sistema, $L$")
    ax.set_ylabel(r"Temperatura crítica, $T_c(L)$")

    ax.grid(True, linestyle="--", alpha=0.5)

    ax.legend(
        loc="best",
        frameon=True
    )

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
# AJUST DE NU PER A UNA MAGNITUD
# ============================================================

def ajusta_nu(temperatures_critiques, clau):

    dades = sorted(
        temperatures_critiques[clau],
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

    diferencia = np.abs(Tc - TC_TEORICA)

    mascara = (
        (diferencia > 0)
        & (~np.isin(L, L_EXCLOSOS))
    )

    L = L[mascara]
    diferencia = diferencia[mascara]

    if len(L) < 3:
        raise ValueError(
            f"No hi ha prou dades per calcular nu amb {clau}."
        )

    x = np.log(L)
    y = np.log(diferencia)

    parametres, cov = np.polyfit(
        x, y, 1, cov=True
    )

    a, b = parametres

    sigma_a = np.sqrt(cov[0, 0])

    if a >= 0:
        raise ValueError(
            f"La pendent del càlcul de nu amb {clau} és positiva."
        )

    nu = -1 / a
    sigma_nu = sigma_a / a**2

    return {
        "L": L,
        "x": x,
        "y": y,
        "a": a,
        "b": b,
        "sigma_a": sigma_a,
        "nu": nu,
        "sigma_nu": sigma_nu,
    }


# ============================================================
# GRÀFIC DE NU
# COMPARACIÓ ENTRE CAPACITAT I SUSCEPTIBILITAT
# ============================================================

def genera_grafica_nu(temperatures_critiques):

    resultat_c = ajusta_nu(
        temperatures_critiques,
        "capacidad"
    )

    resultat_Xi = ajusta_nu(
        temperatures_critiques,
        "susceptibilidad"
    )

    configuracions = [
        {
            "resultat": resultat_c,
            "label": r"Capacitat calorífica $c$",
            "marker": "o",
        },
        {
            "resultat": resultat_Xi,
            "label": r"Susceptibilitat $\Xi$",
            "marker": "s",
        },
    ]

    fig, ax = plt.subplots(figsize=(10, 7))

    for configuracio in configuracions:

        resultat = configuracio["resultat"]

        x = resultat["x"]
        y = resultat["y"]

        a = resultat["a"]
        b = resultat["b"]

        ax.scatter(
            x,
            y,
            marker=configuracio["marker"],
            s=75,
            label=configuracio["label"]
        )

        x_fit = np.linspace(x.min(), x.max(), 200)
        y_fit = a * x_fit + b

        ax.plot(
            x_fit,
            y_fit,
            linestyle="--",
            linewidth=2
        )

        for xi, yi, Li in zip(
            x, y, resultat["L"]
        ):

            ax.annotate(
                f"L={int(Li)}",
                (xi, yi),
                xytext=(5, 7),
                textcoords="offset points",
                fontsize=8
            )

    text_resultat = (
        rf"$\nu_c = {resultat_c['nu']:.5f}"
        rf"\pm{resultat_c['sigma_nu']:.5f}$" "\n"
        rf"$\nu_\Xi = {resultat_Xi['nu']:.5f}"
        rf"\pm{resultat_Xi['sigma_nu']:.5f}$"
    )

    ax.text(
        0.97,
        0.97,
        text_resultat,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment="top",
        horizontalalignment="right",
        bbox=dict(
            boxstyle="round",
            facecolor="white",
            alpha=0.9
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

    ax.legend(
        loc="lower left",
        frameon=True,
        fontsize=9
    )

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_nu.png"

    fig.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\n" + "=" * 65)
    print("COMPARACIÓ DELS EXPONENTS CRÍTICS NU")
    print("=" * 65)

    print("\nA partir de la capacitat calorífica:")
    print(
        f"Pendent a_c = {resultat_c['a']:.8f} "
        f"± {resultat_c['sigma_a']:.8f}"
    )
    print(f"Ordenada b_c = {resultat_c['b']:.8f}")
    print(
        f"nu_c = {resultat_c['nu']:.8f} "
        f"± {resultat_c['sigma_nu']:.8f}"
    )

    print("\nA partir de la susceptibilitat:")
    print(
        f"Pendent a_Xi = {resultat_Xi['a']:.8f} "
        f"± {resultat_Xi['sigma_a']:.8f}"
    )
    print(f"Ordenada b_Xi = {resultat_Xi['b']:.8f}")
    print(
        f"nu_Xi = {resultat_Xi['nu']:.8f} "
        f"± {resultat_Xi['sigma_nu']:.8f}"
    )

    print(f"\nGràfic desat: {output_file}")

    # Retornem els dos resultats.
    # Els altres exponents utilitzaran nu_Xi.
    return {
        "capacidad": resultat_c,
        "susceptibilidad": resultat_Xi,
    }


# ============================================================
# CÀLCUL DE GAMMA
# UTILITZANT NU DE LA SUSCEPTIBILITAT
# ============================================================

def genera_grafica_gamma(temperatures_critiques, resultats_nu):

    nu = resultats_nu["susceptibilidad"]["nu"]
    sigma_nu = resultats_nu["susceptibilidad"]["sigma_nu"]

    dades = sorted(
        temperatures_critiques["susceptibilidad"],
        key=lambda x: x["L"]
    )

    L = np.array(
        [r["L"] for r in dades],
        dtype=float
    )

    Xi_max = np.array(
        [r["maximo"] for r in dades],
        dtype=float
    )

    mascara = (
        (Xi_max > 0)
        & (~np.isin(L, L_EXCLOSOS))
    )

    L = L[mascara]
    Xi_max = Xi_max[mascara]

    if len(L) < 3:
        raise ValueError(
            "No hi ha prou dades per calcular gamma."
        )

    x = np.log(L)
    y = np.log(Xi_max)

    parametres, cov = np.polyfit(
        x, y, 1, cov=True
    )

    a, b = parametres

    sigma_a = np.sqrt(cov[0, 0])

    # gamma/nu = pendent
    gamma = a * nu

    sigma_gamma = np.sqrt(
        (nu * sigma_a)**2
        + (a * sigma_nu)**2
    )

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.scatter(
        x,
        y,
        marker="s",
        s=75,
        label=r"Màxims de la susceptibilitat $\Xi_{\max}$"
    )

    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit + b

    ax.plot(
        x_fit,
        y_fit,
        linestyle="--",
        linewidth=2,
        label="Ajust lineal"
    )

    for i, (xi, yi, Li) in enumerate(zip(x, y, L)):

        desplacament = 8 if i % 2 == 0 else -14

        ax.annotate(
            f"L={int(Li)}",
            (xi, yi),
            xytext=(5, desplacament),
            textcoords="offset points",
            fontsize=8
        )

    text_resultat = (
        rf"$\gamma/\nu = {a:.5f}\pm{sigma_a:.5f}$" "\n"
        rf"$\nu_\Xi = {nu:.5f}\pm{sigma_nu:.5f}$" "\n"
        rf"$\gamma = {gamma:.5f}\pm{sigma_gamma:.5f}$"
    )

    ax.text(
        0.03,
        0.97,
        text_resultat,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment="top",
        horizontalalignment="left",
        bbox=dict(
            boxstyle="round",
            facecolor="white",
            alpha=0.9
        )
    )

    ax.set_title(
        r"Escalat de la susceptibilitat i càlcul de $\gamma$"
    )

    ax.set_xlabel(r"$\log(L)$")
    ax.set_ylabel(r"$\log(\Xi_{\max})$")

    ax.grid(True, linestyle="--", alpha=0.5)

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(0.03, 0.73),
        frameon=True,
        fontsize=9
    )

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_gamma.png"

    fig.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\n" + "=" * 60)
    print("CÀLCUL DE L'EXPONENT CRÍTIC GAMMA")
    print("=" * 60)

    print(f"Pendent a = gamma/nu = {a:.8f} ± {sigma_a:.8f}")
    print(f"Ordenada b = {b:.8f}")
    print(f"nu (susceptibilitat) = {nu:.8f} ± {sigma_nu:.8f}")
    print(f"gamma = {gamma:.8f} ± {sigma_gamma:.8f}")

    print(f"\nGràfic desat: {output_file}")


# ============================================================
# CÀLCUL DE BETA
# MÈTODE B: ESCALAT DE MIDA FINITA
# UTILITZANT NU DE LA SUSCEPTIBILITAT
# ============================================================

def genera_grafica_beta(resultats, resultats_nu):

    nu = resultats_nu["susceptibilidad"]["nu"]
    sigma_nu = resultats_nu["susceptibilidad"]["sigma_nu"]

    dades_beta = []

    print("\n" + "=" * 60)
    print("MAGNETITZACIÓ A LA TEMPERATURA CRÍTICA")
    print("=" * 60)

    for resultat in resultats:

        L = resultat["L"]

        T = np.asarray(resultat["T"], dtype=float)
        m = np.asarray(resultat["magnetitzacio"], dtype=float)

        # Excloure dimensions no desitjades
        if L in L_EXCLOSOS:
            print(f"L={L}: exclòs de l'ajust.")
            continue

        # Ordenar les dades per temperatura
        ordre = np.argsort(T)
        T = T[ordre]
        m = m[ordre]

        # Eliminar temperatures repetides
        T_uniques, indexs = np.unique(T, return_index=True)
        m_uniques = m[indexs]

        T = T_uniques
        m = m_uniques

        # Comprovar que Tc teòrica està dins del rang simulat
        if TC_TEORICA < T.min() or TC_TEORICA > T.max():

            print(
                f"L={L}: no es pot interpolar a Tc={TC_TEORICA:.6f}. "
                f"Rang disponible: [{T.min():.6f}, {T.max():.6f}]"
            )
            continue

        # Interpolació de la magnetització a Tc teòrica
        m_Tc = np.interp(
            TC_TEORICA,
            T,
            m
        )

        if m_Tc <= 0:
            print(f"L={L}: magnetització no positiva, s'ignora.")
            continue

        dades_beta.append({
            "L": L,
            "m_Tc": m_Tc,
        })

        print(
            f"L={L}: m(Tc) = {m_Tc:.8f}"
        )

    if len(dades_beta) < 3:
        raise ValueError(
            "No hi ha prou dimensions vàlides per calcular beta."
        )

    dades_beta = sorted(
        dades_beta,
        key=lambda x: x["L"]
    )

    L = np.array(
        [r["L"] for r in dades_beta],
        dtype=float
    )

    m_Tc = np.array(
        [r["m_Tc"] for r in dades_beta],
        dtype=float
    )

    # Transformació logarítmica
    x = np.log(L)
    y = np.log(m_Tc)

    # Ajust lineal:
    # log(m) = a*log(L) + b
    parametres, cov = np.polyfit(
        x, y, 1, cov=True
    )

    a, b = parametres

    sigma_a = np.sqrt(cov[0, 0])

    # a = -beta/nu
    beta_sobre_nu = -a

    # beta = -a*nu
    beta = -a * nu

    # Propagació d'incerteses
    sigma_beta = np.sqrt(
        (nu * sigma_a)**2
        + (a * sigma_nu)**2
    )

    # ========================================================
    # GRÀFIC
    # ========================================================

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.scatter(
        x,
        y,
        marker="^",
        s=85,
        label=r"Magnetització $m(T_c,L)$"
    )

    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit + b

    ax.plot(
        x_fit,
        y_fit,
        linestyle="--",
        linewidth=2,
        label="Ajust lineal"
    )

    for xi, yi, Li in zip(x, y, L):

        ax.annotate(
            f"L={int(Li)}",
            (xi, yi),
            xytext=(5, 8),
            textcoords="offset points",
            fontsize=8
        )

    text_resultat = (
        rf"$-\beta/\nu = {a:.5f}\pm{sigma_a:.5f}$" "\n"
        rf"$\nu_\Xi = {nu:.5f}\pm{sigma_nu:.5f}$" "\n"
        rf"$\beta = {beta:.5f}\pm{sigma_beta:.5f}$"
    )

    ax.text(
        0.97,
        0.97,
        text_resultat,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment="top",
        horizontalalignment="right",
        bbox=dict(
            boxstyle="round",
            facecolor="white",
            alpha=0.9
        )
    )

    ax.set_title(
        r"Escalat de la magnetització i càlcul de $\beta$"
    )

    ax.set_xlabel(r"$\log(L)$")
    ax.set_ylabel(r"$\log(m(T_c,L))$")

    ax.grid(True, linestyle="--", alpha=0.5)

    ax.legend(
        loc="lower left",
        frameon=True,
        fontsize=9
    )

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_beta.png"

    fig.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # ========================================================
    # RESULTATS
    # ========================================================

    print("\n" + "=" * 60)
    print("CÀLCUL DE L'EXPONENT CRÍTIC BETA")
    print("=" * 60)

    print(f"Pendent a = -beta/nu = {a:.8f} ± {sigma_a:.8f}")
    print(f"Ordenada b = {b:.8f}")
    print(f"-beta/nu = {a:.8f}")
    print(f"nu (susceptibilitat) = {nu:.8f} ± {sigma_nu:.8f}")
    print(f"beta = {beta:.8f} ± {sigma_beta:.8f}")

    print(f"\nGràfic desat: {output_file}")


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

    # Ajustos parabòlics i temperatures crítiques
    temperatures_critiques = genera_figures(resultats)

    # Gràfic Tc(L): capacitat calorífica i susceptibilitat
    genera_grafica_Tc(temperatures_critiques)

    # Càlcul de nu: dos mètodes
    resultats_nu = genera_grafica_nu(temperatures_critiques)

    # Càlcul de gamma utilitzant nu de la susceptibilitat
    genera_grafica_gamma(
        temperatures_critiques,
        resultats_nu
    )

    # Càlcul de beta utilitzant nu de la susceptibilitat
    genera_grafica_beta(
        resultats,
        resultats_nu
    )


if __name__ == "__main__":
    main()
