import streamlit as st

from scout_bot.data import load_all
from scout_bot.models import ROLE_PROFILES
from scout_bot.scoring import format_driver_list, prepare_role_view, score_players

st.set_page_config(page_title="Ettan Scout Bot", layout="wide")

st.title("Ettan Scout Bot")
st.caption("MVP för rollprofilbaserad scouting i Ettan.")

players, stats, squads = load_all()

role_keys = list(ROLE_PROFILES.keys())
selected_role = st.sidebar.selectbox("Välj rollprofil", role_keys, index=1)
profile = ROLE_PROFILES[selected_role]

scores, breakdowns = score_players(players, stats, squads, profile)

st.subheader(f"Top 25: {profile.label}")
role_view = prepare_role_view(scores).head(25)
st.dataframe(role_view, use_container_width=True)

st.divider()

st.subheader("Sök spelare")
player_names = scores["player_name"].tolist()
selected_player = st.selectbox("Välj spelare", player_names)
player_row = scores.loc[scores["player_name"] == selected_player].iloc[0]
breakdown = breakdowns[int(player_row["player_id"])]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Fit Score", f"{breakdown.fit_score:.1f}")
col2.metric("RollFit", f"{breakdown.roll_fit:.1f}")
col3.metric("AgePotential", f"{breakdown.age_potential:.1f}")
col4.metric("Availability", f"{breakdown.availability:.1f}")

st.write(
    {
        "Player": player_row["player_name"],
        "Team": player_row["team"],
        "Age": int(player_row["age"]),
        "Gap Penalty": f"{breakdown.gap_penalty:.1f}",
        "Top drivers": format_driver_list(breakdown.top_drivers),
    }
)

st.markdown(
    """
**Scoring (MVP)**
- **RollFit:** viktad normalisering av rollens statistik.
- **AgePotential:** yngre spelare rankas högre (17–35 år).
- **Availability:** minuter senaste 12 månaderna.
- **GapScore:** straffar >3 matcher i rad utanför matchtrupp för etablerade spelare.
"""
)
