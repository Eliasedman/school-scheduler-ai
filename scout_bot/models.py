from dataclasses import dataclass


@dataclass(frozen=True)
class RoleProfile:
    key: str
    label: str
    weights: dict[str, float]


ROLE_PROFILES: dict[str, RoleProfile] = {
    "GK": RoleProfile(
        key="GK",
        label="Goalkeeper",
        weights={
            "psxg_gk_per90": 0.35,
            "save_pct": 0.25,
            "crosses_stopped_pct": 0.15,
            "passes_completed_pct": 0.15,
            "long_passes_completed_pct": 0.10,
        },
    ),
    "CB": RoleProfile(
        key="CB",
        label="Center Back",
        weights={
            "duels_won_pct": 0.25,
            "aerials_won_pct": 0.20,
            "interceptions_per90": 0.20,
            "tackles_won_per90": 0.15,
            "passes_completed_pct": 0.10,
            "forward_passes_per90": 0.10,
        },
    ),
    "FB": RoleProfile(
        key="FB",
        label="Fullback",
        weights={
            "tackles_won_per90": 0.20,
            "interceptions_per90": 0.15,
            "progressive_carries_per90": 0.20,
            "crosses_completed_per90": 0.15,
            "forward_passes_per90": 0.15,
            "key_passes_per90": 0.15,
        },
    ),
    "DM": RoleProfile(
        key="DM",
        label="Defensive Midfielder",
        weights={
            "interceptions_per90": 0.20,
            "tackles_won_per90": 0.20,
            "passes_completed_pct": 0.15,
            "forward_passes_per90": 0.15,
            "progressive_passes_per90": 0.15,
            "duels_won_pct": 0.15,
        },
    ),
    "CM": RoleProfile(
        key="CM",
        label="Central Midfielder",
        weights={
            "progressive_passes_per90": 0.20,
            "key_passes_per90": 0.20,
            "forward_passes_per90": 0.20,
            "pressures_per90": 0.15,
            "tackles_won_per90": 0.15,
            "shots_per90": 0.10,
        },
    ),
    "AM": RoleProfile(
        key="AM",
        label="Attacking Midfielder",
        weights={
            "shots_per90": 0.20,
            "xg_per90": 0.20,
            "key_passes_per90": 0.20,
            "assists_per90": 0.15,
            "progressive_passes_per90": 0.15,
            "take_ons_completed_per90": 0.10,
        },
    ),
    "W": RoleProfile(
        key="W",
        label="Winger",
        weights={
            "shots_per90": 0.15,
            "xg_per90": 0.15,
            "key_passes_per90": 0.15,
            "crosses_completed_per90": 0.15,
            "take_ons_completed_per90": 0.20,
            "progressive_carries_per90": 0.20,
        },
    ),
    "FW": RoleProfile(
        key="FW",
        label="Forward",
        weights={
            "shots_per90": 0.25,
            "xg_per90": 0.20,
            "goals_per90": 0.20,
            "touches_in_box_per90": 0.15,
            "assists_per90": 0.10,
            "pressures_per90": 0.10,
        },
    ),
}
