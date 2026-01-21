from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from scout_bot.models import RoleProfile


@dataclass(frozen=True)
class ScoreBreakdown:
    roll_fit: float
    age_potential: float
    availability: float
    gap_penalty: float
    fit_score: float
    top_drivers: list[tuple[str, float]]


ROLL_FIT_WEIGHT = 0.5
AGE_POTENTIAL_WEIGHT = 0.2
AVAILABILITY_WEIGHT = 0.2
GAP_WEIGHT = 0.1


STAT_COLUMNS = {
    "psxg_gk_per90",
    "save_pct",
    "crosses_stopped_pct",
    "passes_completed_pct",
    "long_passes_completed_pct",
    "duels_won_pct",
    "aerials_won_pct",
    "interceptions_per90",
    "tackles_won_per90",
    "forward_passes_per90",
    "progressive_carries_per90",
    "crosses_completed_per90",
    "key_passes_per90",
    "progressive_passes_per90",
    "shots_per90",
    "xg_per90",
    "assists_per90",
    "take_ons_completed_per90",
    "goals_per90",
    "touches_in_box_per90",
    "pressures_per90",
}


def normalize_series(series: pd.Series) -> pd.Series:
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series([50.0] * len(series), index=series.index)
    return (series - min_val) / (max_val - min_val) * 100


def ensure_stat_columns(stats: pd.DataFrame, profile: RoleProfile) -> pd.DataFrame:
    stats = stats.copy()
    for stat in profile.weights:
        if stat not in stats.columns:
            stats[stat] = 0.0
    return stats


def compute_roll_fit(stats: pd.DataFrame, profile: RoleProfile) -> pd.Series:
    normalized = {}
    for stat in profile.weights:
        normalized[stat] = normalize_series(stats[stat])
    weighted = sum(normalized[stat] * weight for stat, weight in profile.weights.items())
    return weighted


def compute_age_potential(players: pd.DataFrame, player_index: pd.Index) -> pd.Series:
    age = players["age"].clip(lower=17, upper=35)
    normalized = 100 - (age - 17) / (35 - 17) * 100
    return normalized.reindex(player_index).fillna(50.0)


def compute_availability(stats: pd.DataFrame) -> pd.Series:
    minutes = stats["minutes_12m"].clip(lower=0)
    return normalize_series(minutes)


def compute_gap_penalty(
    squads: pd.DataFrame, established: pd.Series, player_index: pd.Index
) -> pd.Series:
    penalty = pd.Series(0.0, index=player_index)
    for player_id, group in squads.sort_values("match_date").groupby("player_id"):
        if not established.get(player_id, False):
            continue
        streak = 0
        max_streak = 0
        for status in group["squad_status"]:
            if status == "not_in_squad":
                streak += 1
            else:
                streak = 0
            max_streak = max(max_streak, streak)
        if max_streak > 3:
            penalty.loc[player_id] = min(20.0, (max_streak - 3) * 5.0)
    return penalty


def score_players(
    players: pd.DataFrame,
    stats: pd.DataFrame,
    squads: pd.DataFrame,
    profile: RoleProfile,
) -> tuple[pd.DataFrame, dict[int, ScoreBreakdown]]:
    stats_indexed = stats.set_index("player_id").copy()
    players_indexed = players.set_index("player_id").copy()
    stats_indexed = ensure_stat_columns(stats_indexed, profile)
    roll_fit = compute_roll_fit(stats_indexed, profile)
    age_potential = compute_age_potential(players_indexed, stats_indexed.index)
    availability = compute_availability(stats_indexed)
    established = stats_indexed["minutes_12m"] >= 900
    gap_penalty = compute_gap_penalty(squads, established, stats_indexed.index)
    fit_score = (
        roll_fit * ROLL_FIT_WEIGHT
        + age_potential * AGE_POTENTIAL_WEIGHT
        + availability * AVAILABILITY_WEIGHT
        - gap_penalty * GAP_WEIGHT
    )
    fit_score = fit_score.clip(lower=0, upper=100)

    stats_with_scores = stats_indexed.copy()
    stats_with_scores["roll_fit"] = roll_fit
    stats_with_scores["age_potential"] = age_potential
    stats_with_scores["availability"] = availability
    stats_with_scores["gap_penalty"] = gap_penalty
    stats_with_scores["fit_score"] = fit_score
    stats_with_scores = stats_with_scores.reset_index()
    stats_with_scores = stats_with_scores.merge(
        players[["player_id", "player_name", "team", "age"]], on="player_id", how="left"
    )

    breakdowns: dict[int, ScoreBreakdown] = {}
    normalized = {}
    for stat in profile.weights:
        normalized[stat] = normalize_series(stats_indexed[stat])
    for _, row in stats_with_scores.iterrows():
        drivers = [
            (stat, normalized[stat].loc[row["player_id"]] * profile.weights[stat])
            for stat in profile.weights
        ]
        drivers_sorted = sorted(drivers, key=lambda item: item[1], reverse=True)
        breakdowns[row["player_id"]] = ScoreBreakdown(
            roll_fit=float(row["roll_fit"]),
            age_potential=float(row["age_potential"]),
            availability=float(row["availability"]),
            gap_penalty=float(row["gap_penalty"]),
            fit_score=float(row["fit_score"]),
            top_drivers=drivers_sorted[:3],
        )

    return stats_with_scores.sort_values("fit_score", ascending=False), breakdowns


def prepare_role_view(scores: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "player_name",
        "team",
        "age",
        "fit_score",
        "roll_fit",
        "age_potential",
        "availability",
        "gap_penalty",
        "minutes_12m",
    ]
    return scores[columns].sort_values("fit_score", ascending=False)


def format_driver_list(drivers: list[tuple[str, float]]) -> str:
    return ", ".join(f"{stat} ({value:.1f})" for stat, value in drivers)
