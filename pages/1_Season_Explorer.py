
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

# Streamlit creates the interactive web page.
import streamlit as st

# Pandas helps us read, filter, and analyze our dataset.
import pandas as pd

# Plotly Express creates interactive charts.
import plotly.express as px

# Import our shared professional dancer name cleaning function.
from navigation import (
    render_top_navigation,
    render_bottom_navigation
)

from data_utils import load_dwts_data, clean_professional_names
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

# Configure this page's title, icon, and layout.
st.set_page_config(
    page_title="Season Explorer | Dancing with the Data",
    page_icon="🪩",
    layout="wide"
)


# Display shared top navigation.
render_top_navigation("Season Explorer")


# --------------------------------------------------
# LOAD THE DATA
# --------------------------------------------------

# Cache the dataset so Streamlit doesn't need to
# reload the CSV every time someone changes a filter.
@st.cache_data
def load_data():
    return load_dwts_data()


dwts = load_data()

# Create a cleaned professional dancer name column.
# Use our shared function to keep names consistent across pages.
# The original ballroom_partner column remains unchanged.
dwts["pro_name"] = clean_professional_names(
    dwts["ballroom_partner"]
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------
# Use a consistent gold section label across the dashboard.
st.markdown(
    "<p style='color: #D4AF37; font-size: 14px; "
    "font-weight: 600; letter-spacing: 3px;'>"
    "EXPLORE THE BALLROOM"
    "</p>",
    unsafe_allow_html=True
)

st.title("Season Explorer")

st.write(
    "Explore contestants, professional partners, "
    "winners, and results from every season of "
    "Dancing with the Stars!"
)


# --------------------------------------------------
# SEASON SELECTOR
# --------------------------------------------------

# Find the seasons that actually exist in our dataset.
# Sorting in reverse puts the newest season first.
available_seasons = sorted(
    dwts["season"].dropna().unique(),
    reverse=True
)

# Create a dropdown for visitors to choose a season.
selected_season = st.selectbox(
    "Choose a season to explore:",
    available_seasons
)

# Filter the dataset to include only the selected season.
season_data = dwts[
    dwts["season"] == selected_season
].copy()


# --------------------------------------------------
# SEASON OVERVIEW
# --------------------------------------------------

st.header(f"Season {selected_season} Overview")

# Count the number of contestants in this season.
contestant_count = len(season_data)

# Find the winning couple using final placement.
winner_data = season_data[
    season_data["placement"] == 1
]

# Display two summary metrics side by side.
col1, col2 = st.columns(2)

with col1:
    st.metric(
        label="Total Contestants",
        value=contestant_count
    )

with col2:
    st.metric(
        label="Winning Couple",
        value=(
            winner_data.iloc[0]["celebrity_name"]
            if not winner_data.empty
            else "Not Available"
        )
    )

# Show the winning professional separately.
if not winner_data.empty:
    winning_pro = winner_data.iloc[0]["pro_name"]
    st.success(f"🏆 Winning Professional Dancer: {winning_pro}")


# --------------------------------------------------
# CONTESTANT STANDINGS
# --------------------------------------------------

st.header("Contestant Standings")

# Keep the columns most useful to visitors.
standings = season_data[
    [
        "placement",
        "celebrity_name",
        "pro_name",
        "celebrity_industry",
        "results"
    ]
].copy()

# Sort contestants by their final placement.
standings = standings.sort_values(
    by="placement",
    ascending=True
)

# Give columns more readable names.
standings = standings.rename(
    columns={
        "placement": "Placement",
        "celebrity_name": "Celebrity",
        "pro_name": "Professional Partner",
        "celebrity_industry": "Industry",
        "results": "Result"
    }
)

# Display an interactive table.
st.dataframe(
    standings,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# WEEKLY JUDGES' SCORE ANALYSIS
# --------------------------------------------------

st.header("Weekly Judges' Scores")

# Explain how the dataset records judges' scores.
# Some scores include averaged performances, team dances,
# or bonus points, so recorded values can exceed 10.
st.write(
    "Explore contestants' average recorded judges' scores "
    "throughout the season. Scores may include adjustments "
    "for multiple dances, team performances, and bonus points. "
    "Missing values and post-elimination zeros are excluded."
)

# Create a list to store the weekly scores for each contestant.
weekly_scores = []

# Loop through every contestant in the selected season.
for _, contestant in season_data.iterrows():

    # Our dataset contains score columns for up to 11 weeks.
    for week in range(1, 12):

        # Build the four possible judge column names for this week.
        judge_columns = [
            f"week{week}_judge{judge}_score"
            for judge in range(1, 5)
        ]

        # Get this contestant's scores for the current week.
        scores = pd.to_numeric(
            contestant[judge_columns],
            errors="coerce"
        )

        # Ignore missing scores and zero placeholders.
        valid_scores = scores[(scores.notna()) & (scores > 0)]

        # Only add a record when at least one valid score exists.
        if not valid_scores.empty:
            weekly_scores.append(
                {
                    "Celebrity": contestant["celebrity_name"],
                    "Week": week,
                    "Average Judge Score": valid_scores.mean()
                }
            )

# Convert the list of weekly records into a DataFrame.
weekly_df = pd.DataFrame(weekly_scores)

# --------------------------------------------------
# INTERACTIVE SCORE CHART
# --------------------------------------------------

if not weekly_df.empty:

    # Allow visitors to select which contestants to compare.
    contestants = sorted(weekly_df["Celebrity"].unique())

    selected_contestants = st.multiselect(
        "Choose contestants to compare:",
        options=contestants,
        default=contestants
    )

    # Only show scores for the selected contestants.
    chart_data = weekly_df[
        weekly_df["Celebrity"].isin(selected_contestants)
    ]

    if not chart_data.empty:

        
        # Create one line per contestant.
        fig = px.line(
            chart_data,
            x="Week",
            y="Average Judge Score",
            color="Celebrity",
            markers=True,
            title=f"Season {selected_season}: Weekly Score Trends",
            color_discrete_sequence=[
    "#D4AF37",  # Mirrorball gold
    "#B9A3D4",  # Soft lavender
    "#8C6BB1",  # Muted purple
    "#E8C875",  # Champagne gold
    "#D18B9B",  # Dusty rose
    "#7FB7B0",  # Muted teal
    "#A8A4C8",  # Periwinkle
    "#C58B62",  # Warm bronze
    "#D6B4C8",  # Soft mauve
    "#8BA6C9",  # Muted blue
            ],
    )

        # Customize the chart's axes and tooltip.
        fig.update_layout(
            # Allow the chart to accommodate recorded bonus points.
            yaxis_range=[0, max(10, weekly_df["Average Judge Score"].max() + 0.5)],
            xaxis=dict(dtick=1),

            # Show all contestants' scores for the hovered week.
            hovermode="x unified",

            height=550
        )

        # Display the interactive chart.
        st.plotly_chart(
            fig,
            use_container_width=True
        )


    else:
        st.info("Select at least one contestant to view the chart.")

else:
    st.info("No weekly judges' scores are available for this season.")


# --------------------------------------------------
# SEASON SCORING STATISTICS
# --------------------------------------------------

st.header("Season Scoring Statistics")

if not weekly_df.empty:

    # Find the contestant with the highest single-week
    # average judges' score.
    highest_week = weekly_df.loc[
        weekly_df["Average Judge Score"].idxmax()
    ]

    # Calculate each contestant's average score across
    # all the weeks in which they received valid scores.
    season_averages = (
        weekly_df.groupby("Celebrity")["Average Judge Score"]
        .mean()
        .sort_values(ascending=False)
    )

    # Find the contestant with the highest season average.
    scoring_leader = season_averages.index[0]
    scoring_leader_average = season_averages.iloc[0]

    # Find each contestant's first and last scored weeks.
    # Sorting ensures that first() and last() refer to
    # their actual chronological performances.
    sorted_scores = weekly_df.sort_values(
        ["Celebrity", "Week"]
    )

    improvement = (
        sorted_scores.groupby("Celebrity")["Average Judge Score"]
        .agg(["first", "last", "count"])
    )

    # Only compare contestants with at least two scored weeks.
    improvement = improvement[
        improvement["count"] >= 2
    ].copy()

    # Calculate how much each contestant improved.
    improvement["Change"] = (
        improvement["last"] - improvement["first"]
    )

    # Create three columns for our statistics.
    col1, col2, col3 = st.columns(3)

    with col1:
        # Some recorded weekly scores may include bonus points,
        # so we do not assume the maximum possible score is 10.
        st.metric(
            "Highest Recorded Weekly Average",
            f"{highest_week['Average Judge Score']:.2f}"
        )

        st.caption(
            f"{highest_week['Celebrity']} — "
            f"Week {highest_week['Week']}"
        )

    with col2:
        if not improvement.empty:
            most_improved = improvement["Change"].idxmax()
            biggest_change = improvement.loc[
                most_improved, "Change"
            ]

            st.metric(
                "Most Improved",
                f"+{biggest_change:.2f}"
                if biggest_change >= 0
                else f"{biggest_change:.2f}"
            )
            st.caption(most_improved)
        else:
            st.metric("Most Improved", "N/A")
            st.caption("Not enough weekly scores")

    with col3:
        st.metric(
            "Season Scoring Leader",
            f"{scoring_leader_average:.2f}"
        )
        st.caption(scoring_leader)

    # Explain how the scoring statistics are calculated.
    # # Recorded scores may include bonus points and averaged performances.
    # # Only weeks with valid scores are included in these calculations.
    st.caption(
    "Statistics are based on recorded judges' scores, which may "
    "include bonus points and averaged performances. "
    "Most Improved compares each contestant's first and last "
    "scored weeks. Season averages include only weeks with "
    "valid scores and are not adjusted for the number of weeks competed."
)

else:
    st.info("No scoring statistics are available for this season.")


# --------------------------------------------------
# WEEKLY SCORING LEADERBOARD
# --------------------------------------------------

st.header("Weekly Scoring Leaderboard")

st.write(
    "Choose a competition week to see how contestants "
    "ranked based on their average judges' scores."
)

# Find all weeks with at least one valid score.
available_weeks = sorted(weekly_df["Week"].unique()) if not weekly_df.empty else []

if available_weeks:

    # Let visitors choose which week to explore.
    selected_week = st.selectbox(
        "Choose a week:",
        available_weeks
    )

    # Keep only the scores for the selected week.
    week_data = weekly_df[
        weekly_df["Week"] == selected_week
    ].copy()

    # Sort contestants from highest to lowest score.
    week_data = week_data.sort_values(
        by="Average Judge Score",
        ascending=False
    )

    # Create ranking numbers, giving tied scores
    # the same rank.
    week_data["Rank"] = (
        week_data["Average Judge Score"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Reorder the columns for a cleaner table.
    leaderboard = week_data[
        ["Rank", "Celebrity", "Average Judge Score"]
    ].copy()

    # Display the scores to two decimal places.
    st.dataframe(
        leaderboard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Average Judge Score": st.column_config.NumberColumn(
                "Average Judge Score",
                format="%.2f"
            )
        }
    )

else:
    st.info("No weekly scoring data is available.")


# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

render_bottom_navigation("Season Explorer")
