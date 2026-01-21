from __future__ import annotations

import os

import pandas as pd

from scout_bot.adapters import CsvAdapter, SQLiteAdapter


def get_adapter() -> CsvAdapter | SQLiteAdapter:
    source = os.getenv("SCOUT_DATA_SOURCE", "csv").lower()
    if source == "sqlite":
        return SQLiteAdapter(db_path=os.getenv("SCOUT_DB_PATH", "data/scout.db"))
    return CsvAdapter()


def load_players() -> pd.DataFrame:
    return get_adapter().load_players()


def load_stats() -> pd.DataFrame:
    return get_adapter().load_stats()


def load_squads() -> pd.DataFrame:
    return get_adapter().load_squads()


def load_all() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    adapter = get_adapter()
    return adapter.load_players(), adapter.load_stats(), adapter.load_squads()
