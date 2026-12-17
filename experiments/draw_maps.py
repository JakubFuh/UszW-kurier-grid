"""Rysuje wszystkie mapy do plików results/map_<nazwa>.png.

Uruchomienie (z katalogu głównego repozytorium):
    python experiments/draw_maps.py
"""

import sys
from pathlib import Path

REPOSITORY_DIRECTORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_DIRECTORY / "src"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb

from maps import MAPS

CELL_COLORS = {
    "#": "#404040",
    ".": "#ffffff",
    "S": "#4a90d9",
    "P": "#f5a623",
    "T": "#d0021b",
    "D": "#8b572a",
    "C": "#7ed321",
}
CELL_LABELS = {"S": "S", "P": "P", "T": "T", "D": "D", "C": "C"}


def draw_map(map_definition, output_path):
    layout = map_definition.layout
    number_of_rows = len(layout)
    number_of_columns = len(layout[0])
    image = [[to_rgb(CELL_COLORS[cell]) for cell in row] for row in layout]

    figure, axis = plt.subplots(figsize=(number_of_columns * 0.45, number_of_rows * 0.45))
    axis.imshow(image)
    for row_index, row in enumerate(layout):
        for column_index, cell in enumerate(row):
            if cell in CELL_LABELS:
                axis.text(column_index, row_index, CELL_LABELS[cell], ha="center", va="center",
                          fontsize=10, fontweight="bold", color="black")
    axis.set_xticks([column - 0.5 for column in range(number_of_columns + 1)], minor=True)
    axis.set_yticks([row - 0.5 for row in range(number_of_rows + 1)], minor=True)
    axis.grid(which="minor", color="#bbbbbb", linewidth=0.5)
    axis.tick_params(which="both", bottom=False, left=False, labelbottom=False, labelleft=False)
    axis.set_title(f"Mapa '{map_definition.name}' (energia {map_definition.maximum_energy})", fontsize=10)
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    plt.close(figure)


def main():
    results_directory = REPOSITORY_DIRECTORY / "results"
    results_directory.mkdir(exist_ok=True)
    for map_definition in MAPS.values():
        output_path = results_directory / f"map_{map_definition.name}.png"
        draw_map(map_definition, output_path)
        print(f"Zapisano: {output_path}")


if __name__ == "__main__":
    main()
