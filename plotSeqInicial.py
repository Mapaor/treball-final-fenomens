import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist
from matplotlib.offsetbox import AnchoredOffsetbox, HPacker, TextArea

plt.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "font.serif": ["Computer Modern Roman"],
    "axes.labelsize": 12,
    "font.size": 12,
    "legend.fontsize": 10,
})


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot simulation measurements within a pass range."
    )
    parser.add_argument("L", type=int, help="Lattice length")
    parser.add_argument("temp", type=float, help="Simulation temperature")
    parser.add_argument("seed", type=int, help="Simulation seed")
    parser.add_argument("--passes-in", type=float, required=True, help="First pass to include")
    parser.add_argument("--passes-out", type=float, required=True, help="Last pass to include")
    parser.add_argument("--hide-seed", action="store_true")
    args = parser.parse_args()

    if args.passes_out <= args.passes_in:
        parser.error("--passes-out must be greater than --passes-in")

    filename = Path(
        f"resultsSeq/SIM-L{args.L}-TEMP{args.temp:.3f}-SEED{args.seed}_EM.seq"
    )
    try:
        data = np.loadtxt(filename, usecols=(0, 1, 2, 3), ndmin=2)
    except OSError as error:
        parser.error(f"No s'ha pogut llegir {filename}: {error}")
    except ValueError as error:
        parser.error(f"Format de dades no vàlid a {filename}: {error}")

    selected = data[(data[:, 0] >= args.passes_in) & (data[:, 0] <= args.passes_out)]
    if selected.size == 0:
        parser.error(
            f"No hi ha mesures entre les passes {args.passes_in:g} i {args.passes_out:g} a {filename}"
        )

    passes, energy, magnetization, _ = selected.T
    system_size = args.L * args.L

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 8), sharex=True)
    title_children: list[Artist] = [
        TextArea(rf"$L = {args.L},\ T = {args.temp:.3f}$", textprops={"fontsize": 14})
    ]
    if not args.hide_seed:
        title_children.append(
            TextArea(f", SEED = {args.seed}", textprops={"fontsize": 14, "color": "gray"})
        )
    title_children.append(
        TextArea(
            f", passes = [{args.passes_in:g}, {args.passes_out:g}]",
            textprops={"fontsize": 12, "color": "gray"},
        )
    )
    title_parts = HPacker(children=title_children, align="center", pad=0, sep=0)
    fig.add_artist(
        AnchoredOffsetbox(
            loc="upper center",
            child=title_parts,
            pad=0,
            frameon=False,
            bbox_to_anchor=(0.5, 0.99),
            bbox_transform=fig.transFigure,
            borderpad=0,
        )
    )

    ax1.plot(passes, energy / system_size, marker="o", markersize=2, linestyle="-", color="blue")
    ax1.set_ylabel(r"Energia $\epsilon$")
    ax1.set_xlabel("Passes")
    ax1.set_ylim(-2.1, 0.1)
    ax1.grid(True, linestyle="--", alpha=0.6)

    ax2.plot(
        passes,
        magnetization / system_size,
        marker="s",
        markersize=2,
        linestyle="-",
        color="red",
    )
    ax2.set_xlabel("Passes")
    ax2.set_ylabel(r"Magnetització $m$")
    ax2.set_ylim(-1.1, 1.1)
    ax2.grid(True, linestyle="--", alpha=0.6)

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    temp_str = f"{args.temp:.3f}".replace(".", "_")
    output = Path(
        f"1.1/epsilon_m_L{args.L}_T{temp_str}_SEED{args.seed}_passes"
        f"{args.passes_in:g}-{args.passes_out:g}.png"
    )
    fig.savefig(output, dpi=300, bbox_inches="tight")
    print(
        f"Creat: {output} ({len(selected)} mesures, de la passa "
        f"{passes[0]:g} a {passes[-1]:g})"
    )


if __name__ == "__main__":
    main()
