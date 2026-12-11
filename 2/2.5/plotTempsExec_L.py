import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Configuració del gràfic: modifica L i les temperatures que vols comparar.
L = 16
TEMPERATURES = [0.8, 2.0, 2.269, 3.0, 8.0]

SCRIPT_DIR = Path(__file__).resolve().parent
LEGACY_CSV_PATH = SCRIPT_DIR / "temps_execucio.csv"
COLORS_T = ["#1f77b4", "#d62728", "#7f7f7f", "#2ca02c", "#9467bd"]


def parse_number(value: str) -> float:
    """Accepta tant la coma decimal regional com el punt decimal estàndard."""
    normalized = value.strip()
    if "," in normalized and "." not in normalized:
        normalized = normalized.replace(",", ".")
    return float(normalized)


def format_with_uncertainty(value: float, uncertainty: float) -> str:
    """Arrodoneix valor i error a una xifra significativa de l'error."""
    if uncertainty <= 0 or not np.isfinite(uncertainty):
        return rf"({value:.3g}\pm{uncertainty:.2g})"

    exponent = int(np.floor(np.log10(uncertainty)))
    if exponent < -3 or exponent >= 4:
        scale = 10.0**exponent
        value_scaled = round(value / scale)
        uncertainty_scaled = round(uncertainty / scale)
        if uncertainty_scaled >= 10:
            exponent += 1
            scale *= 10
            value_scaled = round(value / scale)
            uncertainty_scaled = round(uncertainty / scale)
        return rf"({value_scaled}\pm{uncertainty_scaled})\times10^{{{exponent}}}"

    decimals = max(0, -exponent)
    rounded_value = round(value, decimals)
    rounded_uncertainty = round(uncertainty, decimals)
    return rf"({rounded_value:.{decimals}f}\pm{rounded_uncertainty:.{decimals}f})"


def fit_lineal(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float, float]:
    """Retorna pendent, intercept, errors estàndard i coeficient R²."""
    if len(x) < 3 or np.all(x == x[0]):
        raise SystemExit("Calen almenys tres valors diferents de MCTOT per fer la regressió.")

    (pendent, intercept), covariancia = np.polyfit(x, y, 1, cov=True)
    error_pendent, error_intercept = np.sqrt(np.diag(covariancia))
    residuals = y - (pendent * x + intercept)
    suma_residuals = np.sum(residuals**2)
    suma_total = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1.0 - suma_residuals / suma_total if suma_total > 0 else float("nan")
    return pendent, intercept, error_pendent, error_intercept, r_squared


def carrega_csv(temperature: float) -> tuple[Path, list[dict[str, str]]]:
    temperature_tag = f"{temperature:.3f}".replace(".", "_")
    candidates = list(
        SCRIPT_DIR.glob(f"temps_execucio_T{temperature_tag}_SEED*.csv")
    )
    if candidates:
        csv_path = max(candidates, key=lambda path: path.stat().st_mtime)
    elif LEGACY_CSV_PATH.is_file():
        csv_path = LEGACY_CSV_PATH
    else:
        raise SystemExit(
            f"No s'ha trobat cap CSV per T={temperature:g}. "
            "Genera'l abans amb tempsExecucio.ps1."
        )

    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        required = {"L", "Temperature", "MCTOT", "CPUTimeSeconds"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"Falten columnes al CSV {csv_path.name}: {', '.join(sorted(missing))}")
        rows = list(reader)

    rows = [row for row in rows if int(row["L"]) == L]
    if not rows:
        raise SystemExit(f"El CSV {csv_path.name} no conté dades per L={L}.")
    file_temperatures = {parse_number(row["Temperature"]) for row in rows}
    if len(file_temperatures) != 1 or not np.isclose(
        next(iter(file_temperatures)), temperature
    ):
        raise SystemExit(
            f"El CSV {csv_path.name} no correspon a la temperatura T={temperature:g}."
        )

    for row in rows:
        row["MCTOT"] = parse_number(row["MCTOT"])
        row["CPUTimeSeconds"] = parse_number(row["CPUTimeSeconds"])
    return csv_path, rows


def main() -> None:
    if not TEMPERATURES:
        raise SystemExit("TEMPERATURES no pot ser buit.")

    fig, ax = plt.subplots(figsize=(9, 6))
    for index, temperature in enumerate(TEMPERATURES):
        csv_path, rows = carrega_csv(temperature)
        rows.sort(key=lambda row: row["MCTOT"])
        x = np.array([row["MCTOT"] for row in rows], dtype=float)
        y = np.array([row["CPUTimeSeconds"] for row in rows], dtype=float)
        pendent, intercept, error_pendent, error_intercept, r_squared = fit_lineal(x, y)
        color = COLORS_T[index % len(COLORS_T)]

        ax.plot(x, y, linestyle="none", marker="o", markersize=5, color=color)
        x_fit = np.linspace(np.min(x), np.max(x), 200)
        ax.plot(x_fit, pendent * x_fit + intercept, color=color, linewidth=1.6)

        m_text = format_with_uncertainty(pendent, error_pendent)
        b_text = format_with_uncertainty(intercept, error_intercept)
        label = (
            rf"$T={temperature:g}:\ t={m_text}\,MCTOT+{b_text}\,s;"
            rf"\ R^2={r_squared:.5f}$"
        )
        ax.plot([], [], color=color, label=label)
        print(f"T={temperature:g}: dades llegides de {csv_path.name}")

    ax.set_xlabel("Nombre total de passes $MCTOT$")
    ax.set_ylabel("Temps d'execució (s)")
    ax.set_title(f"Temps d'execució per L={L}")
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend()
    fig.tight_layout()

    temperature_tag = "_".join(f"{temperature:g}".replace(".", "_") for temperature in TEMPERATURES)
    output_path = SCRIPT_DIR / f"temps_execucio_L{L}_T{temperature_tag}.png"
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output_path}")


if __name__ == "__main__":
    main()
