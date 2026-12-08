
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

# Streamlit creates our interactive dashboard.
import streamlit as st

# Pandas helps us load and analyze DWTS competition data.
import pandas as pd

# Plotly creates interactive charts.
import plotly.express as px

# Import our shared professional dancer name cleaner.
from navigation import (
    render_top_navigation,
    render_bottom_navigation
)

from data_utils import load_dwts_data, clean_professional_names


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

# Configure the browser tab and page layout.
st.set_page_config(
    page_title="Records & Statistics | Dancing with the Data",
    page_icon=":material/emoji_events:",
    layout="wide"
)


# Display shared top navigation.
render_top_navigation("Records & Statistics")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# Cache the dataset so Streamlit does not need to
# reload the CSV whenever a visitor changes a selection.
@st.cache_data
def load_data():
    return load_dwts_data()


# Load the DWTS competition dataset.
df = load_data()

# Standardize professional dancer names so that
# each dancer's appearances are grouped together.
df["pro_name"] = clean_professional_names(
    df["ballroom_partner"]
)

# Convert final placements to numeric values.
# Missing or invalid entries become NaN.
df["numeric_placement"] = pd.to_numeric(
    df["placement"],
    errors="coerce"
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

# Display the gold section label used throughout
# our Dancing with the Data dashboard.
st.markdown(
    "<p style='color: #D4AF37; font-weight: 700; "
    "letter-spacing: 3px; margin-bottom: 0;'>"
    "THE HALL OF FAME"
    "</p>",
    unsafe_allow_html=True
)

# Display the page title.
st.title("Records & Statistics")

# Introduce the purpose of the page.
st.write(
    "Explore the biggest achievements, standout performers, "
    "and competition records from Dancing with the Stars. "
    "Discover the professionals and celebrities who made "
    "their mark on the ballroom."
)

st.divider()


# --------------------------------------------------
# COMPETITION AT A GLANCE
# --------------------------------------------------

st.subheader("Competition at a Glance")

# Count the number of unique DWTS seasons.
total_seasons = df["season"].nunique()

# Count the number of celebrity-season appearances.
# This avoids counting duplicate records for the
# same celebrity within a single season.
total_contestants = len(
    df[["celebrity_name", "season"]].drop_duplicates()
)

# Count the number of unique professional dancers.
total_professionals = df["pro_name"].nunique()

# Count the number of different professional dancers
# who have won at least one Mirrorball Trophy.
mirrorball_champions = df.loc[
    df["numeric_placement"] == 1,
    "pro_name"
].nunique()


# --------------------------------------------------
# DISPLAY OVERVIEW STATISTICS
# --------------------------------------------------

# Arrange the four statistics horizontally.
col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Seasons",
        total_seasons
    )

with col2:

    st.metric(
        "Celebrity Entries",
        total_contestants
    )

with col3:

    st.metric(
        "Professional Dancers",
        total_professionals
    )

with col4:

    st.metric(
        "Mirrorball Champions",
        mirrorball_champions
    )


# --------------------------------------------------
# MIRRORBALL HALL OF FAME
# --------------------------------------------------

st.divider()

st.subheader("Mirrorball Hall of Fame")

st.write(
    "Meet the professional dancers who have earned "
    "the most Mirrorball Trophies throughout their "
    "Dancing with the Stars careers."
)


# --------------------------------------------------
# CALCULATE MIRRORBALL WINS
# --------------------------------------------------

# Keep only records where the celebrity finished
# in first place.
winning_couples = df[
    df["numeric_placement"] == 1
].copy()

# Count the number of winning seasons for each
# professional dancer.
mirrorball_leaderboard = (
    winning_couples
    .groupby("pro_name")
    .agg(
        Mirrorball_Wins=("season", "nunique")
    )
    .reset_index()
)

# Sort professionals from most wins to fewest.
# Names are sorted alphabetically when wins are tied.
mirrorball_leaderboard = (
    mirrorball_leaderboard
    .sort_values(
        by=["Mirrorball_Wins", "pro_name"],
        ascending=[False, True]
    )
)


# --------------------------------------------------
# MIRRORBALL HALL OF FAME CHART
# --------------------------------------------------

# Only display the chart when winning records exist.
if not mirrorball_leaderboard.empty:

    # Determine how many professionals are available.
    max_professionals = len(mirrorball_leaderboard)

    # Let visitors choose how many professionals
    # to display in the leaderboard.
    top_n = st.slider(
        "Number of Professionals to Display",
        min_value=1,
        max_value=max_professionals,
        value=min(10, max_professionals)
    )

    # Select the top professionals.
    top_professionals = (
        mirrorball_leaderboard
        .head(top_n)
        .copy()
    )

    # Reverse the order so the professional with
    # the most wins appears at the top of the chart.
    top_professionals = top_professionals.sort_values(
        by=["Mirrorball_Wins", "pro_name"],
        ascending=[True, False]
    )

    # Create an interactive horizontal bar chart.
    fig = px.bar(
        top_professionals,
        x="Mirrorball_Wins",
        y="pro_name",
        orientation="h",
        text="Mirrorball_Wins",
        title="All-Time Mirrorball Leaders"
    )

    # Apply our DWTS-inspired gold color.
    fig.update_traces(
        marker_color="#D4AF37",
        textposition="outside"
    )

    # Customize the chart labels and spacing.
    fig.update_layout(
        xaxis_title="Mirrorball Trophies Won",
        yaxis_title="Professional Dancer",
        xaxis=dict(
            dtick=1
        ),
        margin=dict(
            t=60,
            b=30
        ),
        height=max(400, top_n * 40)
    )

    # Display the interactive chart.
    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Explain how the leaderboard is calculated.
    st.caption(
        "Mirrorball wins are based on recorded first-place "
        "finishes in the dataset. Use the slider above to "
        "explore more professional dancers."
    )

else:

    # Handle datasets without recorded winners.
    st.info(
        "No Mirrorball winning records are available "
        "in the dataset."
    )


# --------------------------------------------------
# HIGHEST-SCORING CELEBRITIES
# --------------------------------------------------

st.divider()

st.subheader("Highest-Scoring Celebrities")

st.write(
    "Discover which celebrities earned the highest recorded "
    "judges' scores throughout their DWTS seasons. "
    "Use the filters to explore the leaderboard."
)


# --------------------------------------------------
# CALCULATE CELEBRITY SCORING STATISTICS
# --------------------------------------------------

# Store the scoring statistics for every celebrity.
celebrity_scoring_records = []

# Each row represents one celebrity's season.
for _, celebrity in df.iterrows():

    # Store the average score for each valid week.
    weekly_averages = []

    # The dataset contains scoring data for up to 11 weeks.
    for week in range(1, 12):

        # Identify the judge score columns for this week.
        judge_columns = [
            f"week{week}_judge{judge}_score"
            for judge in range(1, 5)
        ]

        # Convert recorded scores to numeric values.
        scores = pd.to_numeric(
            celebrity[judge_columns],
            errors="coerce"
        )

        # Exclude missing values and zero placeholders.
        valid_scores = scores[
            scores.notna() & (scores > 0)
        ]

        # Only include weeks with valid scores.
        if not valid_scores.empty:
            weekly_averages.append(valid_scores.mean())

    # Only include celebrities with recorded scores.
    if weekly_averages:

        celebrity_scoring_records.append({
            "Celebrity": celebrity["celebrity_name"],
            "Season": int(celebrity["season"]),
            "Average Score": sum(weekly_averages) / len(weekly_averages),
            "Weeks Scored": len(weekly_averages)
        })


# Convert the records into a DataFrame.
celebrity_scores_df = pd.DataFrame(
    celebrity_scoring_records
)


# --------------------------------------------------
# LEADERBOARD FILTERS
# --------------------------------------------------

# Allow visitors to choose the minimum number
# of scored weeks required for the leaderboard.
minimum_weeks = st.slider(
    "Minimum Weeks Scored",
    min_value=1,
    max_value=11,
    value=5
)

# Allow visitors to choose how many celebrities appear.
top_celebrities = st.slider(
    "Number of Celebrities to Display",
    min_value=5,
    max_value=20,
    value=10
)


# --------------------------------------------------
# FILTER AND RANK CELEBRITIES
# --------------------------------------------------

# Only include celebrities who meet the
# minimum weeks requirement.
filtered_scores = celebrity_scores_df[
    celebrity_scores_df["Weeks Scored"] >= minimum_weeks
].copy()

# Sort by average score, highest first.
filtered_scores = filtered_scores.sort_values(
    by=["Average Score", "Celebrity"],
    ascending=[False, True]
)

# Select the top celebrities.
top_scores = filtered_scores.head(
    top_celebrities
).copy()

# Create labels that include the celebrity's season.
top_scores["Celebrity Label"] = (
    top_scores["Celebrity"]
    + " (Season "
    + top_scores["Season"].astype(str)
    + ")"
)


# --------------------------------------------------
# DISPLAY HIGHEST-SCORING CELEBRITIES CHART
# --------------------------------------------------

if not top_scores.empty:

    # Sort the data so the highest score
    # appears at the top of the horizontal chart.
    top_scores = top_scores.sort_values(
        "Average Score",
        ascending=True
    )

    # Create an interactive horizontal bar chart.
    fig = px.bar(
        top_scores,
        x="Average Score",
        y="Celebrity Label",
        orientation="h",
        text="Average Score",
        title="Highest Average Judges' Scores",
        hover_data={
            "Season": True,
            "Weeks Scored": True,
            "Average Score": ":.2f"
        }
    )

    # Apply our DWTS gold color.
    fig.update_traces(
        marker_color="#D4AF37",
        texttemplate="%{x:.2f}",
        textposition="outside"
    )

    # Format the chart.
    fig.update_layout(
        xaxis_title="Average Judge Score",
        yaxis_title="Celebrity",
        margin=dict(t=60, b=30),
        height=max(450, len(top_scores) * 40)
    )

    # Display the chart.
    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Rankings use the mean of each celebrity's valid "
        "weekly judge-score averages. Missing scores and "
        "zero placeholders are excluded. Recorded values "
        "may include bonus points or averaged performances. "
        "Scoring systems can differ across seasons."
    )

else:

    # Display a message if no celebrities meet
    # the selected minimum weeks requirement.
    st.info(
        "No celebrities meet the selected minimum "
        "weeks requirement. Try lowering the filter."
    )


# --------------------------------------------------
# MOST EXPERIENCED PROFESSIONALS
# --------------------------------------------------

st.divider()

st.subheader("Most Experienced Professionals")

st.write(
    "Discover which professional dancers have competed "
    "in the most Dancing with the Stars seasons and "
    "explore their career achievements."
)


# --------------------------------------------------
# CALCULATE PROFESSIONAL CAREER STATISTICS
# --------------------------------------------------

# Group the competition records by professional dancer.
professional_experience = (
    df.dropna(subset=["pro_name"])
    .groupby("pro_name")
    .agg(
        Seasons_Competed=("season", "nunique"),
        Celebrity_Partnerships=("celebrity_name", "count")
    )
    .reset_index()
)

# Count how many Mirrorball Trophies each dancer has won.
professional_wins = (
    df[df["numeric_placement"] == 1]
    .groupby("pro_name")["season"]
    .nunique()
)

# Match each professional with their recorded win count.
professional_experience["Mirrorball_Wins"] = (
    professional_experience["pro_name"]
    .map(professional_wins)
    .fillna(0)
    .astype(int)
)

# Sort by most seasons competed.
professional_experience = professional_experience.sort_values(
    by=["Seasons_Competed", "pro_name"],
    ascending=[False, True]
)


# --------------------------------------------------
# EXPERIENCE LEADERBOARD FILTER
# --------------------------------------------------

# Let visitors choose how many professionals appear.
experience_top_n = st.slider(
    "Number of Experienced Professionals to Display",
    min_value=5,
    max_value=min(20, len(professional_experience)),
    value=min(10, len(professional_experience))
)

# Keep the selected number of professionals.
top_experienced = professional_experience.head(
    experience_top_n
).copy()

# Sort in ascending order so the most experienced
# dancer appears at the top of the horizontal chart.
top_experienced = top_experienced.sort_values(
    "Seasons_Competed",
    ascending=True
)


# --------------------------------------------------
# DISPLAY EXPERIENCE LEADERBOARD
# --------------------------------------------------

# Create an interactive horizontal bar chart.
fig = px.bar(
    top_experienced,
    x="Seasons_Competed",
    y="pro_name",
    orientation="h",
    text="Seasons_Competed",
    title="Most DWTS Seasons Competed",
    hover_data={
        "Celebrity_Partnerships": True,
        "Mirrorball_Wins": True
    }
)

# Use purple to distinguish career experience
# from the gold Mirrorball and scoring leaderboards.
fig.update_traces(
    marker_color="#8B5CF6",
    textposition="outside"
)

# Customize the chart layout.
fig.update_layout(
    xaxis_title="Seasons Competed",
    yaxis_title="Professional Dancer",
    xaxis=dict(dtick=1),
    margin=dict(t=60, b=30),
    height=max(400, experience_top_n * 40)
)

# Display the interactive chart.
st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Seasons competed counts each unique season in which "
    "a professional dancer appears in the dataset. "
    "Hover over a bar to see recorded celebrity "
    "partnerships and Mirrorball wins."
)

# --------------------------------------------------
# SEASON SCORING RECORDS
# --------------------------------------------------

st.divider()

st.subheader("Season Scoring Records")

st.write(
    "Explore how recorded judges' scores have changed "
    "across Dancing with the Stars seasons. "
    "Compare season averages and standout weekly scores."
)


# --------------------------------------------------
# CALCULATE WEEKLY SCORING DATA
# --------------------------------------------------

# Store valid weekly scoring records across all seasons.
season_scoring_records = []

# Process every celebrity-season record.
for _, celebrity in df.iterrows():

    # Check each of the 11 possible competition weeks.
    for week in range(1, 12):

        # Identify the judge score columns for this week.
        judge_columns = [
            f"week{week}_judge{judge}_score"
            for judge in range(1, 5)
        ]

        # Convert judge scores into numeric values.
        scores = pd.to_numeric(
            celebrity[judge_columns],
            errors="coerce"
        )

        # Exclude missing values and zero placeholders.
        valid_scores = scores[
            scores.notna() & (scores > 0)
        ]

        # Only include weeks with valid scores.
        if not valid_scores.empty:

            season_scoring_records.append({
                "Season": int(celebrity["season"]),
                "Week": week,
                "Celebrity": celebrity["celebrity_name"],
                "Average Judge Score": valid_scores.mean()
            })


# Convert weekly scoring records into a DataFrame.
season_scores_df = pd.DataFrame(
    season_scoring_records
)


# --------------------------------------------------
# CALCULATE SEASON-LEVEL STATISTICS
# --------------------------------------------------

# Group valid weekly scores by season.
season_summary = (
    season_scores_df
    .groupby("Season")
    .agg(
        Average_Score=("Average Judge Score", "mean"),
        Highest_Weekly_Score=("Average Judge Score", "max"),
        Scored_Performances=("Average Judge Score", "count")
    )
    .reset_index()
    .sort_values("Season")
)


# --------------------------------------------------
# SELECT SCORING METRIC
# --------------------------------------------------

# Let visitors choose which scoring statistic to explore.
season_metric = st.radio(
    "Explore Season Scores By:",
    ["Average Judge Score", "Highest Weekly Score"],
    horizontal=True
)

# Choose the appropriate column and chart title.
if season_metric == "Average Judge Score":

    y_column = "Average_Score"
    chart_title = "Average Recorded Judge Score by Season"

else:

    y_column = "Highest_Weekly_Score"
    chart_title = "Highest Recorded Weekly Average by Season"


# --------------------------------------------------
# DISPLAY SEASON SCORING CHART
# --------------------------------------------------

# Create a line chart showing scoring changes over time.
fig = px.line(
    season_summary,
    x="Season",
    y=y_column,
    markers=True,
    title=chart_title,
    hover_data={
        "Scored_Performances": True
    }
)

# Apply our DWTS gold color.
fig.update_traces(
    line_color="#D4AF37",
    marker_color="#D4AF37",
    line_width=3,
    marker=dict(size=8)
)

# Customize the chart.
fig.update_layout(
    xaxis_title="DWTS Season",
    yaxis_title=season_metric,
    xaxis=dict(
        tickmode="linear",
        dtick=2
    ),
    hovermode="x unified",
    margin=dict(t=60, b=30)
)

# Display the interactive scoring chart.
st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Season averages are calculated from all valid recorded "
    "celebrity-week judge-score averages. The highest weekly "
    "score is the maximum recorded celebrity-week average "
    "within each season. Missing scores and zero placeholders "
    "are excluded. Scoring formats, bonus points, and judging "
    "practices have changed over time, so values may not be "
    "directly comparable across seasons."
)


# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

render_bottom_navigation("Records & Statistics")
