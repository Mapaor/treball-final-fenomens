import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.artist import Artist
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.offsetbox import AnchoredOffsetbox, HPacker, TextArea


RESULTS_DIR = Path(__file__).resolve().parent / "resultsSeq"

# Índexs de matriu (base zero): tria (0, 8) o (0, 21).
MATRIX_INDEX_RANGE = (0, 8)


def load_matrices(filename: Path) -> list[np.ndarray]:
    """Load matrices separated by blank lines in a configuration file."""
    matrices = []
    rows = []

    with filename.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if line.strip():
                try:
                    rows.append([float(value) for value in line.split()])
                except ValueError as error:
                    raise ValueError(
                        f"Invalid numeric data in {filename}, line {line_number}"
                    ) from error
            elif rows:
                if any(len(row) != len(rows[0]) for row in rows):
                    raise ValueError(f"Rows have different lengths in {filename}")
                matrix = np.asarray(rows, dtype=float)
                if matrix.ndim != 2:
                    raise ValueError(f"Invalid matrix shape in {filename}")
                matrices.append(matrix)
                rows = []

    if rows:
        matrices.append(np.asarray(rows, dtype=float))

    if not matrices:
        raise ValueError(f"No matrices found in {filename}")

    return matrices


def plot_file(filename: Path, show_seed: bool = True) -> None:
    match = re.fullmatch(
        r"SIM-L(?P<L>\d+)-TEMP(?P<temp>\d+(?:\.\d+)?)-SEED(?P<seed>-?\d+)_map",
        filename.stem,
    )
    if match is None:
        raise ValueError(f"Cannot read L, temperature, and seed from {filename.name}")

    matrices = load_matrices(filename)
    first_index, last_index = MATRIX_INDEX_RANGE
    if first_index < 0 or last_index < first_index:
        raise ValueError(f"Invalid MATRIX_INDEX_RANGE: {MATRIX_INDEX_RANGE}")
    if last_index >= len(matrices):
        raise ValueError(
            f"MATRIX_INDEX_RANGE ends at {last_index}, but {filename} has "
            f"only {len(matrices)} matrices"
        )

    # Pick nine indices uniformly, including both ends of the chosen range.
    span = last_index - first_index
    indices = [first_index + (position * span + 4) // 8 for position in range(9)]

    spin_cmap = LinearSegmentedColormap.from_list(
        "spin_blue_white_red", [(0.0, "blue"), (0.5, "white"), (1.0, "red")]
    )

    fig, axes = plt.subplots(3, 3, figsize=(12, 9), constrained_layout=True)
    fig.suptitle(" ", fontsize=16)
    title_children: list[Artist] = [
        TextArea(
            f"L = {match['L']}, T = {match['temp']}",
            textprops={"fontsize": 14},
        )
    ]
    if show_seed:
        title_children.append(
            TextArea(
                f", SEED = {match['seed']}",
                textprops={"fontsize": 14, "color": "gray"},
            )
        )
    title_parts = HPacker(
        children=title_children,
        align="center",
        pad=0,
        sep=0,
    )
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
    image = None

    for ax, matrix_index in zip(axes.flat, indices):
        image = ax.imshow(
            matrices[matrix_index],
            cmap=spin_cmap,
            vmin=-1,
            vmax=1,
            origin="lower",
            interpolation="nearest",
            aspect="equal",
        )
        ax.set_title(f"Matriu {matrix_index + 1}")
        ax.set_xlabel("x")
        ax.set_ylabel("y")

    assert image is not None
    fig.colorbar(image, ax=axes, label="Espin", ticks=[-1, 0, 1], shrink=0.85)
    output = Path(f"{filename}_3x3.png")
    fig.savefig(output, dpi=100)
    plt.close(fig)
    print(f"Create: {output}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hide-seed", action="store_true")
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--lengths", type=int, nargs="+", required=True)
    parser.add_argument("--temperatures", type=float, nargs="+", required=True)
    args = parser.parse_args()

    files = sorted(RESULTS_DIR.glob(f"SIM-L*-TEMP*-SEED{args.seed}_map.conf"))
    selected_files = []
    for filename in files:
        match = re.fullmatch(
            r"SIM-L(?P<L>\d+)-TEMP(?P<temp>\d+(?:\.\d+)?)-SEED(?P<seed>-?\d+)_map",
            filename.stem,
        )
        if match is None:
            continue
        if int(match.group("L")) in args.lengths and float(match.group("temp")) in args.temperatures:
            selected_files.append(filename)

    if not selected_files:
        raise FileNotFoundError(
            f"No *_map.conf files found for seed {args.seed}, lengths {args.lengths}, "
            f"and temperatures {args.temperatures} in {RESULTS_DIR}"
        )

    for filename in selected_files:
        plot_file(filename, show_seed=not args.hide_seed)


if __name__ == "__main__":
    main()
