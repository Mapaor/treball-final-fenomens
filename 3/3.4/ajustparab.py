
"""
Aquest codi genera les figures i dades necessàries
per resoldre els apartats del 3.4 fins al 4.3.

Anàlisi termodinàmica i escalat crític del model d'Ising 2D.

Genera:
    1. ajuste_c.png
    2. ajuste_chi.png
    3. Tc_L.png
    4. escalado_nu.png
    5. escalado_gamma.png
    6. escalado_beta.png
    7. colapso_magnetitzacio.png
    8. colapso_susceptibilitat.png
    9. magnetitzacio_sense_escalat.png
   10. susceptibilitat_sense_escalat.png

Ajust parabòlic:
    f(T) = a*T² + b*T + d

Temperatura crítica:
    Tc = -b/(2*a)

Escalat de Tc:
    |Tc(L)-Tc(teòrica)| ~ L^(-1/nu)

Susceptibilitat:
    chi_max ~ L^(gamma/nu)

Magnetització:
    m(Tc) ~ L^(-beta/nu)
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

# Dimensions excloses dels ajustos d'escalat.
# Es mantenen en els ajustos parabòlics i en els gràfics.
L_EXCLOSOS = [48]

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
        "filename": "ajuste_chi",
        "title": "Susceptibilitat magnètica",
        "ylabel": r"$\chi$",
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
        magnetitzacio_abs = data[:, 5]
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

        # Magnetització absoluta per espín
        magnetitzacio = magnetitzacio_abs / n_spins

        resultats.append({
            "L": L,
            "T": temperatura,
            "capacidad": capacidad,
            "susceptibilidad": susceptibilidad,
            "m": magnetitzacio,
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
        raise ValueError("Calen almenys 3 temperatures.")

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

            text_ajust = (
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
                text_ajust,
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
        ax.legend(title="Simulació i ajust", frameon=True)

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
# GRÀFICS SENSE ESCALAT
# ============================================================

def genera_grafics_sense_escalat(resultats):

    grafics = (
        {
            "key": "m",
            "filename": "magnetitzacio_sense_escalat.png",
            "title": "Magnetització absoluta en funció de la temperatura",
            "ylabel": r"$\langle |m| \rangle$",
        },
        {
            "key": "susceptibilidad",
            "filename": "susceptibilitat_sense_escalat.png",
            "title": "Susceptibilitat en funció de la temperatura",
            "ylabel": r"$\chi$",
        },
    )

    for magnitud in grafics:

        fig, ax = plt.subplots(figsize=(9, 6))

        for resultat in resultats:

            L = resultat["L"]
            T = resultat["T"]
            valors = resultat[magnitud["key"]]

            ordre = np.argsort(T)
            T = T[ordre]
            valors = valors[ordre]

            ax.plot(
                T,
                valors,
                marker="o",
                markersize=3,
                linewidth=1.2,
                label=rf"$L={L}$"
            )

        ax.set_xlabel(r"Temperatura, $T$")
        ax.set_ylabel(magnitud["ylabel"])
        ax.set_title(magnitud["title"])

        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(title="Mida del sistema")

        fig.tight_layout()

        output_file = OUTPUT_DIR / magnitud["filename"]

        fig.savefig(
            output_file,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

        print(
            f"\nGràfic sense escalat desat: {output_file}"
        )


# ============================================================
# GRÀFIC Tc(L)
# ============================================================

def genera_grafica_Tc(temperatures_critiques):

    fig, ax = plt.subplots(figsize=(9, 6))

    dades_c = sorted(
        temperatures_critiques["capacidad"],
        key=lambda x: x["L"]
    )

    dades_chi = sorted(
        temperatures_critiques["susceptibilidad"],
        key=lambda x: x["L"]
    )

    L_c = [r["L"] for r in dades_c]
    Tc_c = [r["Tc"] for r in dades_c]

    L_chi = [r["L"] for r in dades_chi]
    Tc_chi = [r["Tc"] for r in dades_chi]

    ax.plot(
        L_c,
        Tc_c,
        marker="o",
        markersize=8,
        linewidth=2,
        label=r"Capacitat calorífica $c$"
    )

    ax.plot(
        L_chi,
        Tc_chi,
        marker="s",
        markersize=8,
        linewidth=2,
        label=r"Susceptibilitat magnètica $\chi$"
    )

    ax.axhline(
        TC_TEORICA,
        color="black",
        linestyle="--",
        linewidth=1.8,
        label=rf"$T_c$ teòrica = {TC_TEORICA:.5f}"
    )

    for L, Tc in zip(L_c, Tc_c):
        ax.annotate(
            f"{Tc:.5f}",
            (L, Tc),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

    for L, Tc in zip(L_chi, Tc_chi):
        ax.annotate(
            f"{Tc:.5f}",
            (L, Tc),
            xytext=(0, -15),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

    ax.set_title(r"Temperatura crítica en funció de $L$")
    ax.set_xlabel(r"Mida del sistema, $L$")
    ax.set_ylabel(r"Temperatura crítica, $T_c(L)$")

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(frameon=True)

    fig.tight_layout()

    output_file = OUTPUT_DIR / "Tc_L.png"

    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"\nGràfic desat: {output_file}")


# ============================================================
# CÀLCUL DE NU
# ============================================================

def genera_grafica_nu(temperatures_critiques):

    fig, ax = plt.subplots(figsize=(10, 7))
    resultats_nu = {}

    magnituds = (
        {
            "key": "capacidad",
            "label": r"Capacitat calorífica $c$",
            "marker": "o",
        },
        {
            "key": "susceptibilidad",
            "label": r"Susceptibilitat magnètica $\chi$",
            "marker": "s",
        },
    )

    for magnitud in magnituds:

        dades = sorted(
            temperatures_critiques[magnitud["key"]],
            key=lambda x: x["L"]
        )

        L = np.array([r["L"] for r in dades], dtype=float)
        Tc = np.array([r["Tc"] for r in dades], dtype=float)

        # Excloure dimensions seleccionades dels ajustos
        mascara_L = ~np.isin(L, L_EXCLOSOS)
        L = L[mascara_L]
        Tc = Tc[mascara_L]

        diferencia = np.abs(Tc - TC_TEORICA)

        mascara = diferencia > 0
        L = L[mascara]
        diferencia = diferencia[mascara]

        if len(L) < 3:
            print(
                f"No hi ha prou dades per calcular nu: "
                f"{magnitud['key']}"
            )
            continue

        x = np.log(L)
        y = np.log(diferencia)

        parametres, cov = np.polyfit(x, y, 1, cov=True)

        a, b = parametres
        sigma_a = np.sqrt(cov[0, 0])

        if a >= 0:
            nu = np.nan
            sigma_nu = np.nan
            print(f"AVÍS: pendent positiva per a {magnitud['key']}.")

        else:
            nu = -1 / a
            sigma_nu = sigma_a / a**2

        resultats_nu[magnitud["key"]] = {
            "a": a,
            "sigma_a": sigma_a,
            "b": b,
            "nu": nu,
            "sigma_nu": sigma_nu,
        }

        ax.scatter(
            x,
            y,
            marker=magnitud["marker"],
            s=75,
            label=magnitud["label"]
        )

        x_fit = np.linspace(x.min(), x.max(), 200)
        y_fit = a * x_fit + b

        ax.plot(
            x_fit,
            y_fit,
            linestyle="--",
            linewidth=2,
            label=rf"Ajust: $a={a:.5f}\pm{sigma_a:.5f}$"
        )

        for xi, yi, Li in zip(x, y, L):
            ax.annotate(
                f"L={int(Li)}",
                (xi, yi),
                xytext=(5, 6),
                textcoords="offset points",
                fontsize=8
            )

        print("\n" + "=" * 60)
        print(f"ESCALAT: {magnitud['label']}")
        print("=" * 60)
        print(f"Pendent a = {a:.8f} ± {sigma_a:.8f}")
        print(f"Ordenada b = {b:.8f}")
        print(f"nu = {nu:.8f} ± {sigma_nu:.8f}")

    text_nu = ""

    for key, resultat in resultats_nu.items():

        nu = resultat["nu"]
        sigma_nu = resultat["sigma_nu"]

        if np.isfinite(nu):

            nom = (
                r"$\nu_c$" if key == "capacidad"
                else r"$\nu_\chi$"
            )

            text_nu += (
                f"{nom} = {nu:.5f} ± {sigma_nu:.5f}\n"
                f"Pendent = {resultat['a']:.5f} "
                f"± {resultat['sigma_a']:.5f}\n\n"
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
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"\nGràfic desat: {output_file}")

    return resultats_nu


# ============================================================
# CÀLCUL DE GAMMA
# ============================================================

def genera_grafica_gamma(temperatures_critiques, resultats_nu):

    dades = sorted(
        temperatures_critiques["susceptibilidad"],
        key=lambda x: x["L"]
    )

    L = np.array([r["L"] for r in dades], dtype=float)
    chi_max = np.array([r["maximo"] for r in dades], dtype=float)

    mascara = (
        (~np.isin(L, L_EXCLOSOS))
        & (L > 0)
        & (chi_max > 0)
    )

    L = L[mascara]
    chi_max = chi_max[mascara]

    if len(L) < 3:
        raise ValueError(
            "No hi ha prou dimensions per calcular gamma."
        )

    x = np.log(L)
    y = np.log(chi_max)

    parametres, cov = np.polyfit(x, y, 1, cov=True)

    a, b = parametres
    sigma_a = np.sqrt(cov[0, 0])

    nu = resultats_nu["susceptibilidad"]["nu"]
    sigma_nu = resultats_nu["susceptibilidad"]["sigma_nu"]

    gamma = a * nu

    sigma_gamma = np.sqrt(
        (nu * sigma_a)**2
        + (a * sigma_nu)**2
    )

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.scatter(L, chi_max, s=75, label=r"$\chi_{\max}$")

    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit + b

    ax.plot(
        np.exp(x_fit),
        np.exp(y_fit),
        "--",
        label=rf"Ajust: $\gamma/\nu={a:.5f}\pm{sigma_a:.5f}$"
    )

    for Li, yi in zip(L, chi_max):
        ax.annotate(
            f"L={int(Li)}",
            (Li, yi),
            xytext=(5, 5),
            textcoords="offset points"
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"Mida del sistema, $L$")
    ax.set_ylabel(r"Susceptibilitat màxima, $\chi_{\max}$")
    ax.set_title(r"Càlcul de l'exponent crític $\gamma$")
    ax.grid(True, which="both", linestyle="--", alpha=0.5)
    ax.legend()

    ax.text(
        0.04,
        0.96,
        rf"$\gamma/\nu={a:.5f}\pm{sigma_a:.5f}$" "\n"
        rf"$\nu={nu:.5f}\pm{sigma_nu:.5f}$" "\n"
        rf"$\gamma={gamma:.5f}\pm{sigma_gamma:.5f}$",
        transform=ax.transAxes,
        va="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.85)
    )

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_gamma.png"
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\n" + "=" * 60)
    print("CÀLCUL DE GAMMA")
    print("=" * 60)
    print(f"Pendent gamma/nu = {a:.8f} ± {sigma_a:.8f}")
    print(f"nu = {nu:.8f} ± {sigma_nu:.8f}")
    print(f"gamma = {gamma:.8f} ± {sigma_gamma:.8f}")
    print(f"Gràfic desat: {output_file}")

    return {
        "gamma": gamma,
        "sigma_gamma": sigma_gamma,
        "gamma_sobre_nu": a,
        "sigma_a": sigma_a,
    }


# ============================================================
# CÀLCUL DE BETA - MÈTODE B
# ============================================================

def genera_grafica_beta(resultats, resultats_nu):

    dades_beta = []

    for resultat in resultats:

        L = resultat["L"]

        if L in L_EXCLOSOS:
            continue

        T = resultat["T"]
        m = resultat["m"]

        ordre = np.argsort(T)
        T = T[ordre]
        m = m[ordre]

        # Només interpolar si Tc teòrica és dins del rang simulat
        if TC_TEORICA < T.min() or TC_TEORICA > T.max():
            print(
                f"AVÍS: Tc teòrica fora del rang de temperatures "
                f"per a L={L}. S'exclou del càlcul de beta."
            )
            continue

        m_tc = np.interp(TC_TEORICA, T, m)

        if m_tc > 0:
            dades_beta.append({
                "L": L,
                "m_tc": m_tc,
            })

    if len(dades_beta) < 3:
        raise ValueError(
            "No hi ha prou dades per calcular beta."
        )

    dades_beta.sort(key=lambda x: x["L"])

    L = np.array([r["L"] for r in dades_beta], dtype=float)
    m_tc = np.array([r["m_tc"] for r in dades_beta], dtype=float)

    x = np.log(L)
    y = np.log(m_tc)

    parametres, cov = np.polyfit(x, y, 1, cov=True)

    a, b = parametres
    sigma_a = np.sqrt(cov[0, 0])

    nu = resultats_nu["susceptibilidad"]["nu"]
    sigma_nu = resultats_nu["susceptibilidad"]["sigma_nu"]

    beta = -a * nu

    sigma_beta = np.sqrt(
        (nu * sigma_a)**2
        + (a * sigma_nu)**2
    )

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.scatter(
        L,
        m_tc,
        s=75,
        label=r"$m(T_c)$"
    )

    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit + b

    ax.plot(
        np.exp(x_fit),
        np.exp(y_fit),
        "--",
        label=rf"Ajust: $-\beta/\nu={a:.5f}\pm{sigma_a:.5f}$"
    )

    for Li, yi in zip(L, m_tc):
        ax.annotate(
            f"L={int(Li)}",
            (Li, yi),
            xytext=(5, 5),
            textcoords="offset points"
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"Mida del sistema, $L$")
    ax.set_ylabel(
        r"Magnetització absoluta a $T_c$, $\langle |m| \rangle$"
    )
    ax.set_title(r"Càlcul de l'exponent crític $\beta$")
    ax.grid(True, which="both", linestyle="--", alpha=0.5)
    ax.legend()

    ax.text(
        0.04,
        0.96,
        rf"$-\beta/\nu={a:.5f}\pm{sigma_a:.5f}$" "\n"
        rf"$\nu={nu:.5f}\pm{sigma_nu:.5f}$" "\n"
        rf"$\beta={beta:.5f}\pm{sigma_beta:.5f}$",
        transform=ax.transAxes,
        va="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.85)
    )

    fig.tight_layout()

    output_file = OUTPUT_DIR / "escalado_beta.png"
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print("\n" + "=" * 60)
    print("CÀLCUL DE BETA - MÈTODE B")
    print("=" * 60)
    print(f"Pendent -beta/nu = {a:.8f} ± {sigma_a:.8f}")
    print(f"nu = {nu:.8f} ± {sigma_nu:.8f}")
    print(f"beta = {beta:.8f} ± {sigma_beta:.8f}")
    print(f"Gràfic desat: {output_file}")

    return {
        "beta": beta,
        "sigma_beta": sigma_beta,
        "beta_sobre_nu": -a,
        "sigma_a": sigma_a,
    }


# ============================================================
# COL·LAPSE DE LA MAGNETITZACIÓ ABSOLUTA
# ============================================================

def genera_colapso_magnetitzacio(resultats, resultats_nu, resultat_beta):

    nu = resultats_nu["susceptibilidad"]["nu"]
    beta = resultat_beta["beta"]

    if not np.isfinite(nu) or not np.isfinite(beta):
        raise ValueError(
            "No es poden generar els col·lapses amb exponents no vàlids."
        )

    fig, ax = plt.subplots(figsize=(9, 6))

    for resultat in resultats:

        L = resultat["L"]
        T = resultat["T"]
        m = resultat["m"]

        ordre = np.argsort(T)
        T = T[ordre]
        m = m[ordre]

        X = (T - TC_TEORICA) * L**(1 / nu)
        Y = m * L**(beta / nu)

        ax.plot(
            X,
            Y,
            "o-",
            markersize=3,
            linewidth=1,
            label=f"L = {L}"
        )

    ax.set_xlabel(r"$(T-T_c)L^{1/\nu}$")
    ax.set_ylabel(r"$\langle |m| \rangle L^{\beta/\nu}$")
    ax.set_title("Col·lapse de la magnetització absoluta")

    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(title="Mida del sistema")

    fig.tight_layout()

    output_file = OUTPUT_DIR / "colapso_magnetitzacio.png"
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"\nCol·lapse de la magnetització desat: {output_file}")


# ============================================================
# COL·LAPSE DE LA SUSCEPTIBILITAT
# ============================================================

def genera_colapso_susceptibilitat(resultats, resultats_nu, resultat_gamma):

    nu = resultats_nu["susceptibilidad"]["nu"]
    gamma = resultat_gamma["gamma"]

    if not np.isfinite(nu) or not np.isfinite(gamma):
        raise ValueError(
            "No es poden generar els col·lapses amb exponents no vàlids."
        )

    fig, ax = plt.subplots(figsize=(9, 6))

    for resultat in resultats:

        L = resultat["L"]
        T = resultat["T"]
        chi = resultat["susceptibilidad"]

        ordre = np.argsort(T)
        T = T[ordre]
        chi = chi[ordre]

        X = (T - TC_TEORICA) * L**(1 / nu)
        Y = chi * L**(-gamma / nu)

        ax.plot(
            X,
            Y,
            "o-",
            markersize=3,
            linewidth=1,
            label=f"L = {L}"
        )

    ax.set_xlabel(r"$(T-T_c)L^{1/\nu}$")
    ax.set_ylabel(r"$\chi L^{-\gamma/\nu}$")
    ax.set_title("Col·lapse de la susceptibilitat")

    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(title="Mida del sistema")

    fig.tight_layout()

    output_file = OUTPUT_DIR / "colapso_susceptibilitat.png"
    fig.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"\nCol·lapse de la susceptibilitat desat: {output_file}")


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

    print(f"Dimensions excloses dels ajustos d'escalat: {L_EXCLOSOS}")

    # Ajustos parabòlics i temperatures crítiques
    temperatures_critiques = genera_figures(resultats)

    # Gràfics sense escalat
    genera_grafics_sense_escalat(resultats)

    # Gràfic Tc(L)
    genera_grafica_Tc(temperatures_critiques)

    # Càlcul de nu
    resultats_nu = genera_grafica_nu(temperatures_critiques)

    # Càlcul de gamma
    resultat_gamma = genera_grafica_gamma(
        temperatures_critiques,
        resultats_nu
    )

    # Càlcul de beta pel mètode B
    resultat_beta = genera_grafica_beta(
        resultats,
        resultats_nu
    )

    # Col·lapse de la magnetització absoluta
    genera_colapso_magnetitzacio(
        resultats,
        resultats_nu,
        resultat_beta
    )

    # Col·lapse de la susceptibilitat
    genera_colapso_susceptibilitat(
        resultats,
        resultats_nu,
        resultat_gamma
    )


if __name__ == "__main__":
    main()
