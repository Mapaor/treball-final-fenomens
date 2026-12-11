import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Temperatura del CSV que es vol representar.
TEMPERATURE = 0.8

SCRIPT_DIR = Path(__file__).resolve().parent
LEGACY_CSV_PATH = SCRIPT_DIR / "temps_execucio.csv"
COLORS_L = {16: "#1f77b4", 64: "#d62728", 256: "#7f7f7f"}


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


def regressio_lineal(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float, float]:
    """Retorna pendent, intercept, errors estàndard i coeficient R²."""
    if len(x) < 3 or np.all(x == x[0]):
        raise SystemExit("Calen almenys tres valors de MCTOT diferents per a la regressió.")

    (pendent, intercept), covariancia = np.polyfit(x, y, 1, cov=True)
    error_pendent, error_intercept = np.sqrt(np.diag(covariancia))
    residuals = y - (pendent * x + intercept)
    suma_residuals = np.sum(residuals**2)
    suma_total = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1.0 - suma_residuals / suma_total if suma_total > 0 else float("nan")
    return pendent, intercept, error_pendent, error_intercept, r_squared


def main() -> None:
    temperature_tag = f"{TEMPERATURE:.3f}".replace(".", "_")
    csv_candidates = list(
        SCRIPT_DIR.glob(f"temps_execucio_T{temperature_tag}_SEED*.csv")
    )
    if csv_candidates:
        csv_path = max(csv_candidates, key=lambda path: path.stat().st_mtime)
    elif LEGACY_CSV_PATH.is_file():
        csv_path = LEGACY_CSV_PATH
    else:
        raise SystemExit(
            f"No s'ha trobat cap CSV per T={TEMPERATURE:g} a {SCRIPT_DIR}. "
            "Executa abans tempsExecucio.ps1 per a aquesta temperatura."
        )

    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {"L", "Temperature", "MCTOT", "CPUTimeSeconds"}
        missing = required_columns.difference(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"Falten columnes al CSV: {', '.join(sorted(missing))}")
        data = list(reader)

    if not data:
        raise SystemExit(f"El CSV no conté dades: {csv_path}")
    try:
        for row in data:
            row["L"] = int(row["L"])
            row["MCTOT"] = parse_number(row["MCTOT"])
            row["CPUTimeSeconds"] = parse_number(row["CPUTimeSeconds"])
        temperatures = {row["Temperature"] for row in data}
    except ValueError as error:
        raise SystemExit(f"Hi ha valors no numèrics al CSV: {error}") from error
    if len(temperatures) != 1:
        raise SystemExit(
            "El CSV conté més d'una temperatura; genera cada gràfic amb una sola T."
        )
    temperature = next(iter(temperatures))
    if not np.isclose(float(temperature), TEMPERATURE):
        raise SystemExit(
            f"El CSV {csv_path.name} és per T={temperature}, no per T={TEMPERATURE:g}."
        )
    seed = data[0].get("Seed", "unknown")
    temperature_filename = temperature.replace(".", "_")
    output_path = SCRIPT_DIR / f"temps_execucio_T{temperature_filename}_SEED{seed}.png"
    print(f"Llegint dades de: {csv_path.name}")

    fig, ax = plt.subplots(figsize=(8, 5.5))
    for L in sorted({row["L"] for row in data}):
        subset = sorted(
            (row for row in data if row["L"] == L),
            key=lambda row: row["MCTOT"],
        )
        x = np.array([row["MCTOT"] for row in subset], dtype=float)
        y = np.array([row["CPUTimeSeconds"] for row in subset], dtype=float)
        pendent, intercept, error_pendent, error_intercept, r_squared = regressio_lineal(x, y)
        color = COLORS_L.get(int(L))

        ax.plot(x, y, linestyle="none", marker="o", markersize=5, color=color)
        x_fit = np.linspace(np.min(x), np.max(x), 200)
        ax.plot(x_fit, pendent * x_fit + intercept, color=color, linewidth=1.6)

        m_text = format_with_uncertainty(pendent, error_pendent)
        b_text = format_with_uncertainty(intercept, error_intercept)
        label = (
            rf"$L={L}:\ t={m_text}\,MCTOT+{b_text}\,s;"
            rf"\ R^2={r_squared:.5f}$"
        )
        ax.plot([], [], color=color, label=label)

    ax.set_xlabel("Nombre total de passes $MCTOT$")
    ax.set_ylabel("Temps d'execució (s)")
    ax.set_title(f"Temps d'execució — T={temperature}")
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Gràfic desat a: {output_path}")


if __name__ == "__main__":
    main()
