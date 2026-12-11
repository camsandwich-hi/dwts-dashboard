
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

# Streamlit creates our interactive dashboard.
import streamlit as st

# Pandas helps us load, filter, and analyze DWTS data.
import pandas as pd

# Plotly creates our interactive scoring charts.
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
    page_title="Head-to-Head | Dancing with the Data",
    page_icon=":material/compare_arrows:",
    layout="wide"
)


# Display shared top navigation.
render_top_navigation("Head-to-Head Comparison")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# Cache the dataset so Streamlit does not reload
# the CSV every time a visitor changes a selection.
@st.cache_data
def load_data():
    return load_dwts_data()


# Load the competition dataset.
df = load_data()

# Standardize professional dancer names using
# the cleaning function shared by our other pages.
df["pro_name"] = clean_professional_names(
    df["ballroom_partner"]
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

# Display our gold DWTS-inspired section label.
st.markdown(
    "<p style='color: #D4AF37; font-weight: 700; "
    "letter-spacing: 3px; margin-bottom: 0;'>"
    "THE ULTIMATE SHOWDOWN"
    "</p>",
    unsafe_allow_html=True
)

st.title("Head-to-Head Comparison")

st.write(
    "Put two Dancing with the Stars competitors side by side. "
    "Compare their competition records, scoring statistics, "
    "and ballroom achievements."
)

st.divider()


# --------------------------------------------------
# COMPARISON MODE
# --------------------------------------------------

# Allow visitors to choose between comparing
# celebrities and professional dancers.
comparison_mode = st.radio(
    "Who Would You Like to Compare?",
    ["Celebrities", "Professional Dancers"],
    horizontal=True
)


# --------------------------------------------------
# BUILD THE COMPETITOR LIST
# --------------------------------------------------

if comparison_mode == "Celebrities":

    # Create one option for each celebrity-season pair.
    # Keeping the season lets us identify the exact
    # competition record even if a name appears again.
    celebrity_options = (
        df[["celebrity_name", "season"]]
        .dropna()
        .drop_duplicates()
        .sort_values(
            by=["season", "celebrity_name"],
            ascending=[False, True]
        )
    )

    # Display the newest seasons first.
    # Within each season, names appear alphabetically.
    competitor_names = [
        f"Season {int(row['season'])} — {row['celebrity_name']}"
        for _, row in celebrity_options.iterrows()
    ]

else:

    # Professional dancers are sorted alphabetically.
    competitor_names = sorted(
        df["pro_name"].dropna().unique()
    )


# --------------------------------------------------
# SELECT TWO COMPETITORS
# --------------------------------------------------

# Display both competitor dropdowns side by side.
col1, col2 = st.columns(2)

with col1:

    st.markdown("### Competitor One")

    # Select the first competitor.
    competitor_one_selection = st.selectbox(
        "Select First Competitor",
        competitor_names,
        key=f"competitor_one_{comparison_mode}"
    )


with col2:

    st.markdown("### Competitor Two")

    # Remove the first selection from the second list
    # so visitors cannot select the exact same entry.
    remaining_names = [
        name for name in competitor_names
        if name != competitor_one_selection
    ]

    # Select the second competitor.
    competitor_two_selection = st.selectbox(
        "Select Second Competitor",
        remaining_names,
        key=f"competitor_two_{comparison_mode}"
    )


# --------------------------------------------------
# IDENTIFY THE SELECTED COMPETITORS
# --------------------------------------------------

if comparison_mode == "Celebrities":

    # Separate the season and celebrity name.
    # Example: "Season 34 — Robert Irwin"
    # becomes season 34 and name "Robert Irwin".
    season_one_label, competitor_one = (
        competitor_one_selection.split(" — ", 1)
    )

    season_two_label, competitor_two = (
        competitor_two_selection.split(" — ", 1)
    )

    # Convert season labels into numeric values.
    season_one = int(
        season_one_label.replace("Season ", "")
    )

    season_two = int(
        season_two_label.replace("Season ", "")
    )

else:

    # Professional dancer selections already
    # contain only the dancer's name.
    competitor_one = competitor_one_selection
    competitor_two = competitor_two_selection


# --------------------------------------------------
# DISPLAY COMPARISON HEADING
# --------------------------------------------------

st.divider()

st.subheader(
    f"{competitor_one} vs. {competitor_two}"
)

st.write(
    "Explore how these two competitors compare "
    "throughout their Dancing with the Stars careers."
)


# --------------------------------------------------
# HELPER FUNCTION: WEEKLY JUDGE SCORES
# --------------------------------------------------

def get_weekly_scores(celebrity):

    # Store the average judge score for each
    # week where valid scoring data exists.
    weekly_scores = []

    # The dataset includes up to 11 weeks.
    for week in range(1, 12):

        # Identify the four judge columns for this week.
        judge_columns = [
            f"week{week}_judge{judge}_score"
            for judge in range(1, 5)
        ]

        # Convert the judge scores into numeric values.
        # Missing or invalid entries become NaN.
        scores = pd.to_numeric(
            celebrity[judge_columns],
            errors="coerce"
        )

        # Exclude missing scores and zero placeholders.
        valid_scores = scores[
            scores.notna() & (scores > 0)
        ]

        # Calculate an average only when valid
        # judge scores exist for the week.
        if not valid_scores.empty:

            weekly_scores.append({
                "Week": week,
                "Average Judge Score": valid_scores.mean()
            })

    return weekly_scores


# --------------------------------------------------
# HELPER FUNCTION: CELEBRITY STATISTICS
# --------------------------------------------------

def get_celebrity_stats(celebrity):

    # Calculate the weekly scoring information.
    weekly_scores = get_weekly_scores(celebrity)

    # Extract the weekly averages.
    weekly_averages = [
        week["Average Judge Score"]
        for week in weekly_scores
    ]

    # Calculate the average across scored weeks.
    average_score = (
        sum(weekly_averages) / len(weekly_averages)
        if weekly_averages else None
    )

    # Identify the highest recorded weekly average.
    highest_score = (
        max(weekly_averages)
        if weekly_averages else None
    )

    # Return the statistics needed for comparison.
    return {
        "placement": celebrity["placement"],
        "average_score": average_score,
        "highest_score": highest_score,
        "weeks_scored": len(weekly_averages)
    }


# --------------------------------------------------
# HELPER FUNCTION: FORMAT PLACEMENT
# --------------------------------------------------

def format_placement(place):

    # Handle missing placement information.
    if pd.isna(place):
        return "N/A"

    # Convert the placement to an integer.
    place = int(place)

    # Numbers ending in 11, 12, or 13 use "th".
    if 10 <= place % 100 <= 20:
        suffix = "th"

    else:
        suffix = {
            1: "st",
            2: "nd",
            3: "rd"
        }.get(place % 10, "th")

    return f"{place}{suffix} Place"


# --------------------------------------------------
# CELEBRITY COMPARISON
# --------------------------------------------------

# Display celebrity-specific statistics and charts
# only when Celebrities mode is selected.
if comparison_mode == "Celebrities":

    # Find the first celebrity's exact season record.
    celebrity_one_data = df[
        (df["celebrity_name"] == competitor_one)
        & (df["season"] == season_one)
    ]

    # Find the second celebrity's exact season record.
    celebrity_two_data = df[
        (df["celebrity_name"] == competitor_two)
        & (df["season"] == season_two)
    ]

    # Stop gracefully if a record is unavailable.
    if celebrity_one_data.empty or celebrity_two_data.empty:

        st.warning(
            "Competition data could not be found "
            "for one of the selected celebrities."
        )

        render_bottom_navigation("Head-to-Head Comparison")
        st.stop()

    # Retrieve the matching competition records.
    celebrity_one = celebrity_one_data.iloc[0]
    celebrity_two = celebrity_two_data.iloc[0]

    # Calculate statistics for both celebrities.
    stats_one = get_celebrity_stats(celebrity_one)
    stats_two = get_celebrity_stats(celebrity_two)

    # --------------------------------------------------
    # DISPLAY COMPETITION STATISTICS
    # --------------------------------------------------

    st.subheader("Competition Statistics")

    # Display the two celebrities side by side.
    left, right = st.columns(2)

    with left:

        st.markdown(f"### {competitor_one}")

        st.caption(f"Season {season_one}")

        st.metric(
            "Final Placement",
            format_placement(stats_one["placement"])
        )

        st.metric(
            "Average Judge Score",
            f"{stats_one['average_score']:.2f}"
            if stats_one["average_score"] is not None
            else "N/A"
        )

        st.metric(
            "Highest Weekly Average",
            f"{stats_one['highest_score']:.2f}"
            if stats_one["highest_score"] is not None
            else "N/A"
        )

        st.metric(
            "Weeks Scored",
            stats_one["weeks_scored"]
        )

    with right:

        st.markdown(f"### {competitor_two}")

        st.caption(f"Season {season_two}")

        st.metric(
            "Final Placement",
            format_placement(stats_two["placement"])
        )

        st.metric(
            "Average Judge Score",
            f"{stats_two['average_score']:.2f}"
            if stats_two["average_score"] is not None
            else "N/A"
        )

        st.metric(
            "Highest Weekly Average",
            f"{stats_two['highest_score']:.2f}"
            if stats_two["highest_score"] is not None
            else "N/A"
        )

        st.metric(
            "Weeks Scored",
            stats_two["weeks_scored"]
        )

    # Explain the scoring calculations.
    st.caption(
        "Judge score statistics use recorded weekly averages. "
        "Missing values and zero placeholders are excluded. "
        "Some recorded scores may include bonus points or "
        "averaged performances."
    )

    # --------------------------------------------------
    # WEEKLY SCORING COMPARISON
    # --------------------------------------------------

    st.divider()

    st.subheader("Weekly Scoring Comparison")

    st.write(
        "Compare how each celebrity's judges' scores changed "
        "throughout their respective seasons."
    )

    # Create a list containing both competitors'
    # weekly scoring information.
    comparison_scores = []

    # Process the two celebrities separately.
    for label, celebrity in [
        (
            f"{competitor_one} (Season {season_one})",
            celebrity_one
        ),
        (
            f"{competitor_two} (Season {season_two})",
            celebrity_two
        )
    ]:

        # Calculate this celebrity's weekly scores.
        weekly_scores = get_weekly_scores(celebrity)

        # Add the celebrity's name to each week's record.
        for week in weekly_scores:

            comparison_scores.append({
                "Celebrity": label,
                "Week": week["Week"],
                "Average Judge Score": week["Average Judge Score"]
            })

    # Convert the scoring information into a DataFrame.
    comparison_df = pd.DataFrame(comparison_scores)

    # --------------------------------------------------
    # DISPLAY THE SCORING CHART
    # --------------------------------------------------

    if not comparison_df.empty:

        # Create labels for the chart legend.
        label_one = (
            f"{competitor_one} (Season {season_one})"
        )

        label_two = (
            f"{competitor_two} (Season {season_two})"
        )

        # Create an interactive line chart.
        fig = px.line(
            comparison_df,
            x="Week",
            y="Average Judge Score",
            color="Celebrity",
            markers=True,
            title="Weekly Judges' Scores",
            color_discrete_map={
                label_one: "#D4AF37",
                label_two: "#8B5CF6"
            }
        )

        # Customize line thickness and marker size.
        fig.update_traces(
            line_width=3,
            marker=dict(size=9)
        )

        # Match the layout to our DWTS dashboard.
        fig.update_layout(
            xaxis_title="Competition Week",
            yaxis_title="Average Judge Score",
            xaxis=dict(
                tickmode="linear",
                dtick=1
            ),
            hovermode="x unified",
            legend_title_text="Celebrity",
            margin=dict(
                t=60,
                b=30
            )
        )

        # Display the interactive comparison chart.
        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Explain the chart's scoring methodology.
        st.caption(
            "Each line represents a celebrity's recorded "
            "weekly judge-score averages during their own season. "
            "Missing scores and zero placeholders are excluded. "
            "Recorded values may include bonus points or "
            "averaged performances. Scores across different "
            "seasons may not be directly comparable."
        )

    else:

        # Display a message when no scores are available.
        st.info(
            "No weekly scoring data is available "
            "for these competitors."
        )



# --------------------------------------------------
# PROFESSIONAL DANCER COMPARISON
# --------------------------------------------------

else:

    # --------------------------------------------------
    # CALCULATE PROFESSIONAL DANCER STATISTICS
    # --------------------------------------------------

    def get_pro_stats(pro_name):

        # Find all competition records associated
        # with the selected professional dancer.
        pro_data = df[
            df["pro_name"] == pro_name
        ].copy()

        # Count the number of unique seasons.
        seasons_competed = pro_data["season"].nunique()

        # Convert placement values to numbers.
        # Missing or invalid values become NaN.
        placements = pd.to_numeric(
            pro_data["placement"],
            errors="coerce"
        )

        # Count first-place finishes.
        mirrorball_wins = (placements == 1).sum()

        # Calculate average placement.
        average_placement = placements.mean()

        # Identify the best finishing position.
        best_placement = placements.min()

        # Return the professional's career statistics.
        return {
            "seasons": seasons_competed,
            "wins": int(mirrorball_wins),
            "average_placement": average_placement,
            "best_placement": best_placement
        }


    # Calculate statistics for both professionals.
    pro_stats_one = get_pro_stats(competitor_one)
    pro_stats_two = get_pro_stats(competitor_two)

    # --------------------------------------------------
    # DISPLAY PROFESSIONAL DANCER STATISTICS
    # --------------------------------------------------

    st.subheader("Professional Career Statistics")

    # Display the two professionals side by side.
    left, right = st.columns(2)

    with left:

        st.markdown(f"### {competitor_one}")

        st.metric(
            "Seasons Competed",
            pro_stats_one["seasons"]
        )

        st.metric(
            "Mirrorball Wins",
            pro_stats_one["wins"]
        )

        st.metric(
            "Average Placement",
            f"{pro_stats_one['average_placement']:.2f}"
            if pd.notna(pro_stats_one["average_placement"])
            else "N/A"
        )

        st.metric(
            "Best Placement",
            format_placement(
                pro_stats_one["best_placement"]
            )
        )

    with right:

        st.markdown(f"### {competitor_two}")

        st.metric(
            "Seasons Competed",
            pro_stats_two["seasons"]
        )

        st.metric(
            "Mirrorball Wins",
            pro_stats_two["wins"]
        )

        st.metric(
            "Average Placement",
            f"{pro_stats_two['average_placement']:.2f}"
            if pd.notna(pro_stats_two["average_placement"])
            else "N/A"
        )

        st.metric(
            "Best Placement",
            format_placement(
                pro_stats_two["best_placement"]
            )
        )

    # Explain how these statistics are calculated.
    st.caption(
        "Statistics are based on the professional dancers' "
        "recorded celebrity partnerships in the dataset. "
        "Average placement uses available final placements; "
        "lower values indicate better finishes."
    )

    # --------------------------------------------------
    # PROFESSIONAL CAREER PLACEMENT COMPARISON
    # --------------------------------------------------

    st.divider()

    st.subheader("Career Placement Comparison")

    st.write(
        "Explore how each professional dancer placed "
        "throughout their Dancing with the Stars career."
    )

    # Create a list to store season-by-season results.
    career_records = []

    # Process each selected professional dancer.
    for pro_name in [competitor_one, competitor_two]:

        # Find every season associated with this dancer.
        pro_data = df[
            df["pro_name"] == pro_name
        ].copy()

        # Convert placement values to numbers.
        pro_data["numeric_placement"] = pd.to_numeric(
            pro_data["placement"],
            errors="coerce"
        )

        # Remove records without a valid placement.
        pro_data = pro_data.dropna(
            subset=["numeric_placement", "season"]
        )

        # Add each season's placement to our chart data.
        for _, row in pro_data.iterrows():

            career_records.append({
                "Professional": pro_name,
                "Season": int(row["season"]),
                "Placement": row["numeric_placement"]
            })

    # Convert the results into a DataFrame.
    career_df = pd.DataFrame(career_records)
    # --------------------------------------------------
    # CHART VIEW OPTIONS
    # --------------------------------------------------

    # Let visitors compare professionals by actual DWTS
    # season or by their chronological career appearances.
    chart_view = st.radio(
        "Compare Career Placements By:",
        ["DWTS Season", "Career Appearance"],
        horizontal=True
    )

    # Sort each professional's results chronologically.
    career_df = career_df.sort_values(
        ["Professional", "Season"]
    )

    # Number each professional's appearances starting at 1.
    career_df["Career Appearance"] = (
        career_df.groupby("Professional").cumcount() + 1
    )

    # Choose the horizontal axis based on the selected view.
    if chart_view == "DWTS Season":
        x_column = "Season"
        x_title = "DWTS Season"
    else:
        x_column = "Career Appearance"
        x_title = "Career Appearance"

    # --------------------------------------------------
    # DISPLAY CAREER CHART
    # --------------------------------------------------

    if not career_df.empty:

        # Create a line chart comparing both dancers.
        fig = px.line(
            career_df.sort_values("Season"),
            x=x_column,
            y="Placement",
            color="Professional",
            markers=True,
            # Update the chart title based on the selected view.
            title=f"Final Placement by {chart_view}",
            color_discrete_map={
                competitor_one: "#D4AF37",
                competitor_two: "#8B5CF6"
            }
        )

        # Customize the line thickness and markers.
        fig.update_traces(
            line_width=3,
            marker=dict(size=9)
        )

        # First place is the best result.
        # Reverse the axis and prevent zero from appearing.
        fig.update_yaxes(
            autorange="reversed",
            range=[career_df["Placement"].max() + 0.5, 0.5],
            dtick=1,
            title="Final Placement"
        )

        # Improve the chart's appearance.
        fig.update_layout(
            xaxis_title=x_title,
            xaxis=dict(
                tickmode="linear",
                dtick=1
            ),
            hovermode="x unified",
            legend_title_text="Professional Dancer",
            margin=dict(t=60, b=30)
        )

        # Display the interactive chart.
        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Each point represents a professional dancer's "
            "final placement in a season. Lower placement "
            "numbers indicate better results. Seasons "
            "without recorded placements are excluded."
        )

    else:

        # Display a message if placement data is unavailable.
        st.info(
            "No career placement data is available "
            "for these professional dancers."
        )


# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

render_bottom_navigation("Head-to-Head Comparison")
