from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Per cada L: (T, MCINI, MCD). La temperatura crítica s'escriu 2.269
# (a la taula original hi apareixia 0.2629; assumim que era una errada tipogràfica).
CONFIGURACIO = {
    16: [
        (0.8, 60, 5),
        (2.0, 40, 50),
        (2.269, 300, 500),
        (3.0, 30, 200),
        (8.0, 15, 20),
    ],
    64: [
        (0.8, 400, 3),
        (2.0, 1200, 20),
        (2.269, 300, 500),
        (3.0, 10, 100),
        (8.0, 6, 10),
    ],
    256: [
        (0.8, 2800, 2),
        (2.0, 7500, 6),
        (2.269, 300, 500),
        (3.0, 10, 30),
        (8.0, 4, 4),
    ],
}
SEED = 54321

# Filtres de sortida: None inclou tots els valors disponibles.
# Exemples: FILTRE_L = [16, 256] i FILTRE_T = [0.8, 2.269].
FILTRE_L: list[int] | None = [16, 64, 256]
FILTRE_T: list[float] | None = [2.0, 2.269, 3.0, 8.0]

# False: un PNG i un TXT per cada combinació (L, T) + 3 globals (un per cada L).
# True: un únic PNG i un únic TXT amb totes les configuracions.
SINGLE_FILE = None

# Si s'activa un override, el valor global substitueix el de tota la taula.
OVERRIDE_MCINI_MCD = False
GLOBAL_MCINI = 1000
GLOBAL_MCD = 50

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


def carrega_i_filtra(L: int, T: float, mcini: int, mcd: int):
    filename = RESULTS_DIR / f"SIM-L{L}-TEMP{T:.3f}-SEED{SEED}_EM.seq"
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2), ndmin=2)
    except OSError as error:
        raise SystemExit(f"No s'ha pogut llegir {filename}: {error}") from error
    except ValueError as error:
        raise SystemExit(f"Format de dades no vàlid a {filename}: {error}") from error

    data = data[data[:, 0] >= mcini][::mcd]
    if len(data) < 2:
        raise SystemExit(
            f"Només queden {len(data)} mesures per L={L}, T={T:.3f}; "
            "calen almenys dues per calcular l'ACF."
        )
    return filename, data


def sufix_override() -> str:
    if OVERRIDE_MCINI_MCD:
        return f"_MCINI{GLOBAL_MCINI}_MCD{GLOBAL_MCD}"
    return ""


def configuracions_efectives():
    if OVERRIDE_MCINI_MCD and GLOBAL_MCINI < 0:
        raise ValueError("GLOBAL_MCINI ha de ser no negatiu.")
    if OVERRIDE_MCINI_MCD and GLOBAL_MCD <= 0:
        raise ValueError("GLOBAL_MCD ha de ser positiu.")

    return {
        L: [
            (
                T,
                GLOBAL_MCINI if OVERRIDE_MCINI_MCD else mcini,
                GLOBAL_MCD if OVERRIDE_MCINI_MCD else mcd,
            )
            for T, mcini, mcd in configuracions
            if FILTRE_T is None or any(np.isclose(T, selected_t) for selected_t in FILTRE_T)
        ]
        for L, configuracions in CONFIGURACIO.items()
        if FILTRE_L is None or L in FILTRE_L
    }


def escriu_estadistiques(file, L: int, T: float, mcini: int, mcd: int, filename, data):
    passes, energy, magnetization = data.T
    file.write(f"L={L}, fitxer: {filename.name}\n")
    file.write(f"T={T:g}, MCINI={mcini}, MCD={mcd}, mesures={len(data)}\n")
    file.write(f"Passes seleccionades: {passes[0]:g} - {passes[-1]:g}\n")
    for name, values in (
        ("Energia total E", energy),
        ("Magnetització total M", magnetization),
    ):
        file.write(
            f"{name}: mitjana={np.mean(values):.12g}, "
            f"variància={np.var(values):.12g}\n"
        )
    file.write("\n")


def dibuixa_configuracio(axes, row_offset: int, column: int, L: int,
                         T: float, mcini: int, mcd: int):
    filename, data = carrega_i_filtra(L, T, mcini, mcd)
    _, energy, magnetization = data.T
    lags = np.arange(len(data)) * mcd

    try:
        energy_acf = acf(energy)
        magnetization_acf = acf(magnetization)
    except ValueError as error:
        raise SystemExit(
            f"No es pot calcular l'ACF per L={L}, T={T:.3f}: {error}"
        ) from error

    for row, values, name in (
        (row_offset, energy_acf, "Energia"),
        (row_offset + 1, magnetization_acf, "Magnetització"),
    ):
        axis = axes[row, column]
        axis.plot(lags, values, linewidth=1)
        axis.axhline(1 / np.e, color="tab:red", linestyle="--", linewidth=1)
        axis.axhline(0, color="black", linewidth=0.7)
        axis.grid(True, linestyle="--", alpha=0.5)
        axis.set_ylabel(f"ACF {name}")
        axis.set_ylim(-0.6, 1.1)
        axis.set_yticks([-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
        axis.set_xlabel(r"Retard $k$ (passes MC)")

    axes[row_offset, column].set_title(
        f"L={L}, T={T:g}\nMCINI={mcini}, MCD={mcd}"
    )
    return filename, data


def main() -> None:
    configuracions = configuracions_efectives()
    l_values = list(configuracions)
    if not l_values or any(not items for items in configuracions.values()):
        raise SystemExit("Els filtres FILTRE_L i FILTRE_T no coincideixen amb cap configuració.")
    n_temperatures = max(len(items) for items in configuracions.values())
    if SINGLE_FILE:
        output_txt = OUTPUT_DIR / f"estadistica_All_SEED{SEED}{sufix_override()}.txt"
        fig, axes = plt.subplots(
            2 * len(l_values), n_temperatures,
            figsize=(3.8 * n_temperatures, 3.5 * len(l_values)),
            sharex="col", sharey="row", squeeze=False,
        )
        with output_txt.open("w", encoding="utf-8") as file:
            file.write(f"Estadístiques per a SEED={SEED}\n")
            file.write("Les magnituds són energia i magnetització totals.\n\n")
            for l_index, L in enumerate(l_values):
                for column, (T, mcini, mcd) in enumerate(configuracions[L]):
                    filename, data = dibuixa_configuracio(
                        axes, 2 * l_index, column, L, T, mcini, mcd
                    )
                    escriu_estadistiques(file, L, T, mcini, mcd, filename, data)

        fig.suptitle(f"Autocorrelació per a tots els L — SEED={SEED}")
        fig.tight_layout(rect=(0, 0, 1, 0.96))
        output_png = OUTPUT_DIR / f"acf_All_SEED{SEED}{sufix_override()}.png"
        fig.savefig(output_png, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print(f"Gràfic desat a: {output_png}")
        print(f"Estadístiques desades a: {output_txt}")
        return

    for L in l_values:
        temperatures = configuracions[L]
        combined_fig, combined_axes = plt.subplots(
            2, len(temperatures),
            figsize=(3.8 * len(temperatures), 7),
            sharex="col", sharey="row", squeeze=False,
        )
        combined_txt = OUTPUT_DIR / f"estadistica_L{L}_All_SEED{SEED}{sufix_override()}.txt"
        with combined_txt.open("w", encoding="utf-8") as combined_file:
            combined_file.write(f"Estadístiques agregades per a L={L}, SEED={SEED}\n")
            combined_file.write("Les magnituds són energia i magnetització totals.\n\n")

            for column, (T, mcini, mcd) in enumerate(temperatures):
                fig, axes = plt.subplots(
                    2, 1, figsize=(8, 7), sharex=True, squeeze=False
                )
                filename, data = dibuixa_configuracio(
                    axes, 0, 0, L, T, mcini, mcd
                )
                dibuixa_configuracio(
                    combined_axes, 0, column, L, T, mcini, mcd
                )

                statistics_output = OUTPUT_DIR / (
                    f"estadistica_L{L}_T{T:.3f}_SEED{SEED}{sufix_override()}.txt"
                )
                with statistics_output.open("w", encoding="utf-8") as file:
                    file.write(f"Estadístiques per a L={L}, SEED={SEED}\n")
                    file.write("Les magnituds són energia i magnetització totals.\n\n")
                    escriu_estadistiques(file, L, T, mcini, mcd, filename, data)
                escriu_estadistiques(
                    combined_file, L, T, mcini, mcd, filename, data
                )

                fig.suptitle(f"Autocorrelació — L={L}, T={T:.3f}, SEED={SEED}")
                fig.tight_layout(rect=(0, 0, 1, 0.94))
                output_png = OUTPUT_DIR / f"acf_L{L}_T{T:.3f}_SEED{SEED}{sufix_override()}.png"
                fig.savefig(output_png, dpi=300, bbox_inches="tight")
                plt.close(fig)
                print(f"Gràfic desat a: {output_png}")
                print(f"Estadístiques desades a: {statistics_output}")

        combined_fig.suptitle(f"Autocorrelació per a L={L}, SEED={SEED}")
        combined_fig.tight_layout(rect=(0, 0, 1, 0.94))
        combined_png = OUTPUT_DIR / f"acf_L{L}_All_SEED{SEED}{sufix_override()}.png"
        combined_fig.savefig(combined_png, dpi=300, bbox_inches="tight")
        plt.close(combined_fig)
        print(f"Gràfic agregat desat a: {combined_png}")
        print(f"Estadístiques agregades desades a: {combined_txt}")


if __name__ == "__main__":
    main()
