# UszW-kurier-grid

Projekt z przedmiotu **Uczenie się ze wzmocnieniem** (WEiI PRz, 2026/2027).

**Autor:** Jakub Fuhrman (179482)  
**Temat:** Agent-kurier na gridzie z energią i zamykającymi się przejściami

## Opis

Agent-kurier porusza się po mapie siatkowej, zbiera paczki i wraca z nimi do bazy.
Każdy ruch zużywa energię, którą można odnowić na stacji ładowania. Na mapach są pułapki,
a na mapie trudnej przejście zamyka się po zebraniu dwóch paczek, więc kolejność zbierania ma znaczenie.

Agenci:
- **losowy** – losowa akcja w każdym kroku,
- **zachłanny** – najkrótsza ścieżka (BFS) do najbliższej paczki, potem do bazy,
- **Q-learning** – tablicowy, polityka epsilon-zachłanna.

## Uruchomienie

```bash
git clone https://github.com/JakubFuh/UszW-kurier-grid.git
cd UszW-kurier-grid
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python -m unittest discover tests                  # testy środowiska
python src/main.py --map hard --agent q_learning   # uczenie + podgląd jednego epizodu
python src/main.py --map hard --agent greedy
python experiments/run_first_version.py            # porównanie agentów na wszystkich mapach
python experiments/draw_maps.py                    # rysunki map
```

Opcje `main.py`: `--map {easy,medium,hard}`, `--agent {random,greedy,q_learning}`,
`--episodes`, `--slip` (prawdopodobieństwo poślizgu), `--seed`.

## Zmiana parametrów

- `src/config.py` – nagrody, limit kroków, poślizg, hiperparametry Q-learningu, ustawienia eksperymentów,
- `src/maps.py` – mapy (nową mapę dodaje się jako kolejny wpis w słowniku `MAPS`).

## Struktura repozytorium

```text
UszW-kurier-grid/
|-- src/                 # środowisko, agenci, pętla uczenia
|   `-- agents/          # agent losowy, zachłanny, Q-learning
|-- experiments/         # skrypty eksperymentów
|-- tests/               # testy środowiska
|-- results/             # wyniki (CSV, wykresy)
|-- report/              # raport LaTeX (plik główny: szablon_raportu.tex)
|-- ai_transcripts/      # dokumentacja wsparcia AI
|-- requirements.txt
`-- README.md
```

## Status

Etap E2: działające środowisko, agenci bazowi, Q-learning, plan eksperymentów i wstępne wyniki.
