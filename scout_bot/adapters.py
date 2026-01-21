from __future__ import annotations

import sqlite3
from dataclasses import dataclass

import pandas as pd

DATA_PATHS = {
    "players": "data/players.csv",
    "stats": "data/season_stats.csv",
    "squads": "data/squad_status.csv",
}

REQUIRED_COLUMNS = {
    "players": {"player_id", "player_name", "team", "age", "primary_position"},
    "stats": {"player_id", "minutes_12m"},
    "squads": {"player_id", "match_date", "squad_status"},
}


class DataValidationError(ValueError):
    pass


def _validate_columns(df: pd.DataFrame, required: set[str], label: str) -> None:
    missing = required - set(df.columns)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise DataValidationError(f"Missing required columns in {label}: {missing_list}")


@dataclass(frozen=True)
class CsvAdapter:
    players_path: str = DATA_PATHS["players"]
    stats_path: str = DATA_PATHS["stats"]
    squads_path: str = DATA_PATHS["squads"]

    def load_players(self) -> pd.DataFrame:
        players = pd.read_csv(self.players_path)
        _validate_columns(players, REQUIRED_COLUMNS["players"], self.players_path)
        return players

    def load_stats(self) -> pd.DataFrame:
        stats = pd.read_csv(self.stats_path)
        _validate_columns(stats, REQUIRED_COLUMNS["stats"], self.stats_path)
        return stats

    def load_squads(self) -> pd.DataFrame:
        squads = pd.read_csv(self.squads_path, parse_dates=["match_date"])
        _validate_columns(squads, REQUIRED_COLUMNS["squads"], self.squads_path)
        return squads


@dataclass(frozen=True)
class SQLiteAdapter:
    db_path: str

    def _read_table(self, table: str) -> pd.DataFrame:
        with sqlite3.connect(self.db_path) as connection:
            return pd.read_sql_query(f"SELECT * FROM {table}", connection)

    def load_players(self) -> pd.DataFrame:
        players = self._read_table("players")
        _validate_columns(players, REQUIRED_COLUMNS["players"], "players")
        return players

    def load_stats(self) -> pd.DataFrame:
        stats = self._read_table("season_stats")
        _validate_columns(stats, REQUIRED_COLUMNS["stats"], "season_stats")
        return stats

    def load_squads(self) -> pd.DataFrame:
        squads = self._read_table("squad_status")
        squads["match_date"] = pd.to_datetime(squads["match_date"])
        _validate_columns(squads, REQUIRED_COLUMNS["squads"], "squad_status")
        return squads
