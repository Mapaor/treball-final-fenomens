"""Capacitat calorífica i susceptibilitat del model d'Ising."""

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


DATA_DIR = Path(__file__).resolve().parent / "resultsLoop"
FIT_HALF_WIDTH = 5  # Ajusta 11 punts al voltant del màxim mostrejat.


def fit_peak(temperature, values, name):
    """Ajusta una paràbola local i retorna la temperatura i el valor del pic."""
    peak_index = int(np.argmax(values))
    start = max(0, peak_index - FIT_HALF_WIDTH)
    stop = min(len(values), peak_index + FIT_HALF_WIDTH + 1)
    x = temperature[start:stop]
    y = values[start:stop]

    if len(x) < 3:
        raise ValueError(f"No hi ha prou punts per ajustar el pic de {name}")

    # Center temperatures at the sampled peak for a better-conditioned fit.
    center = temperature[peak_index]
    a, b, c = np.polyfit(x - center, y, 2)
    if a >= 0:
        raise ValueError(f"La paràbola local de {name} no té cap màxim")

    peak_temperature = center - b / (2 * a)
    if peak_temperature < x.min() or peak_temperature > x.max():
        raise ValueError(f"El màxim ajustat de {name} cau fora de l'interval de l'ajust")
    peak_value = a * (peak_temperature - center) ** 2 + b * (peak_temperature - center) + c
    return peak_index, x, (a, b, c, center), peak_temperature, peak_value


def main():
    data_files = sorted(DATA_DIR.glob("*.res"))
    if not data_files:
        raise FileNotFoundError(f"No s'han trobat fitxers .res a {DATA_DIR}")

    for data_file in data_files:
        data = np.loadtxt(data_file)
        if data.ndim != 2 or data.shape[1] < 7:
            raise ValueError(f"S'esperaven almenys 7 columnes a {data_file}")

        system_size = data[:, 0]
        temperature = data[:, 1]
        energy_variance = data[:, 4]
        magnetization_variance = data[:, 6]
        heat_capacity = energy_variance / (system_size * temperature**2)
        susceptibility = magnetization_variance / (system_size * temperature)

        results = []
        for name, values in (("c*", heat_capacity), ("chi*", susceptibility)):
            peak_index, fit_x, coeffs, peak_t, peak_y = fit_peak(temperature, values, name)
            a, b, c, center = coeffs
            fit_y = a * (fit_x - center) ** 2 + b * (fit_x - center) + c
            results.append((name, values, peak_index, fit_x, fit_y, peak_t, peak_y))
            print(
                f"{data_file.name} — {name}: "
                f"temperatura crítica ajustada T*_c,L = {peak_t:.8f}; "
                f"valor del pic {name}(T*_c,L) = {peak_y:.8g}"
            )

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
        for ax, result in zip(axes, results):
            name, values, peak_index, fit_x, fit_y, peak_t, peak_y = result
            ax.plot(temperature, values, ".", markersize=3, label=name)
            ax.plot(fit_x, fit_y, "-", linewidth=2, label="Ajust parabòlic")
            ax.plot(peak_t, peak_y, "x", markersize=9, mew=2, label="Màxim ajustat")
            ax.set_xlabel("Temperatura reduïda, T*")
            ax.set_ylabel(name)
            ax.set_title(f"{name} en funció de T*")
            ax.grid(True, alpha=0.3)
            ax.legend()

        fig.suptitle(data_file.name)
        plt.show()


if __name__ == "__main__":
    main()
