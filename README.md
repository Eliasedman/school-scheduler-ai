# Ettan Scout Bot (MVP)

Streamlit-app för att skapa rollprofiler och ranka spelare med Fit Score.

## Funktioner
- Rollprofiler per position (GK/CB/FB/DM/CM/AM/W/FW).
- Fit Score (0–100) baserat på RollFit, AgePotential, Availability och GapScore.
- Sök spelare + rollprofil med breakdown och top drivers.
- Top 25-lista per rollprofil.

## Kom igång

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Data
CSV-filer i `data/`:
- `players.csv`
- `season_stats.csv`
- `squad_status.csv`

Adapter-strukturen gör det möjligt att byta mot extern datakälla i framtiden.

### Datakällor (MVP)
- **CSV (default):** lägger filer i `data/`.
- **SQLite:** sätt `SCOUT_DATA_SOURCE=sqlite` och (valfritt) `SCOUT_DB_PATH=data/scout.db`.
  Tabellnamn: `players`, `season_stats`, `squad_status`.

### Schema (MVP)
`players.csv`
- `player_id` (int)
- `player_name` (str)
- `team` (str)
- `age` (int)
- `primary_position` (str)

`season_stats.csv`
- `player_id` (int)
- `minutes_12m` (int)
- Rollstatistik per 90 (t.ex. `shots_per90`, `key_passes_per90`, `forward_passes_per90`).

`squad_status.csv`
- `player_id` (int)
- `match_date` (YYYY-MM-DD)
- `squad_status` (`starting`, `bench`, `not_in_squad`)
