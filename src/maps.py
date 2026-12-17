"""Definicje map.

Oznaczenia pól:
    #  ściana
    .  wolne pole
    S  baza (start i miejsce dostawy)
    P  paczka
    T  pułapka (wejście kończy epizod porażką)
    D  przejście, które zamyka się po zebraniu określonej liczby paczek
    C  stacja ładowania (przywraca pełną energię)

Nową mapę dodaje się, wpisując kolejny element do słownika MAPS.
"""

from dataclasses import dataclass


@dataclass
class MapDefinition:
    name: str
    layout: list
    maximum_energy: int
    doors_close_after_packages: int = None
    description: str = ""


MAPS = {
    "easy": MapDefinition(
        name="easy",
        layout=[
            "#########",
            "#S......#",
            "#.#####.#",
            "#.#P....#",
            "#.#.###.#",
            "#...#P..#",
            "#########",
        ],
        maximum_energy=40,
        description="Dwie paczki, brak pułapek i zamykanych przejść.",
    ),
    "medium": MapDefinition(
        name="medium",
        layout=[
            "###########",
            "#S...#...P#",
            "#.##.#.##.#",
            "#.#C...#..#",
            "#.#.##.#T.#",
            "#P.....T.P#",
            "###########",
        ],
        maximum_energy=24,
        description="Trzy paczki, pułapki i mało energii - trzeba skorzystać ze stacji ładowania.",
    ),
    "hard": MapDefinition(
        name="hard",
        layout=[
            "#############",
            "#P...#......#",
            "#.##.#.####.#",
            "#S..CD...T..#",
            "#.##.#.##T#.#",
            "#P...#.....P#",
            "#############",
        ],
        maximum_energy=30,
        doors_close_after_packages=2,
        description=(
            "Trzy paczki. Po zebraniu dwóch paczek przejście D się zamyka, "
            "więc dalszą paczkę trzeba zebrać jako pierwszą."
        ),
    ),
}


def get_map(map_name):
    if map_name not in MAPS:
        raise ValueError(f"Nieznana mapa '{map_name}'. Dostępne: {list(MAPS)}")
    return MAPS[map_name]
