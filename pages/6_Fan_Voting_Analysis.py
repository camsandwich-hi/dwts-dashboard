
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

import streamlit as st
import pandas as pd
import plotly.express as px

# Import our shared data-loading functions.
from data_utils import load_dwts_data, load_fan_support_data

# Import shared dashboard navigation.
from navigation import (
    render_top_navigation,
    render_bottom_navigation
)
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Dancing with the Data | Fan Voting",
    page_icon=":material/groups:",
    layout="wide"
)


# --------------------------------------------------
# DASHBOARD COLORS
# --------------------------------------------------

GOLD = "#D4AF37"
PURPLE = "#8B5CF6"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    return load_dwts_data(), load_fan_support_data()


competition_df, fan_df = load_data()


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------
# Display the shared top navigation.
render_top_navigation("Fan Voting Analysis")
st.markdown(
    """
    <p style="
        color: #D4AF37;
        font-size: 0.9rem;
        font-weight: 700;
        letter-spacing: 4px;
        text-transform: uppercase;
    ">
        THE POWER OF THE AUDIENCE
    </p>
    """,
    unsafe_allow_html=True
)

st.title("Fan Voting Analysis")

st.write(
    "Step beyond the judges' table and explore the "
    "influence of the audience. Discover estimated fan "
    "support, contestant popularity, and the relationship "
    "between judges' scores and audience voting."
)

# Clearly distinguish estimates from official votes.
st.info(
    "Fan support values are model-based estimates, "
    "not officially released audience voting results."
)

st.divider()


# --------------------------------------------------
# SEASON SELECTION
# --------------------------------------------------

# Include every season in the competition dataset,
# even if fan support estimates are unavailable.
available_seasons = sorted(
    competition_df["season"].dropna().unique(),
    reverse=True
)

# Default to the most recent season with estimates.
latest_estimated_season = fan_df["Season"].max()

selected_season = st.selectbox(
    "Select a Season",
    available_seasons,
    index=available_seasons.index(latest_estimated_season),
    format_func=lambda season: f"Season {int(season)}"
)

# Filter fan voting data to the selected season.
season_data = fan_df[
    fan_df["Season"] == selected_season
].copy()


# --------------------------------------------------
# HANDLE UNAVAILABLE FAN SUPPORT DATA
# --------------------------------------------------

if season_data.empty:

    st.warning(
        f"Estimated fan support is not yet available "
        f"for Season {selected_season}."
    )

    st.write(
        "Competition results and judges' scores are "
        "available in the Season Explorer."
    )

    st.page_link(
        "pages/1_Season_Explorer.py",
        label="Explore Season Results",
        icon=":material/arrow_forward:"
    )

    # Display navigation when estimates are unavailable.
    render_bottom_navigation("Fan Voting Analysis")

    # Only stop if the selected season has no estimates.
    st.stop()

# --------------------------------------------------
# IDENTIFY VOTING METHOD
# --------------------------------------------------

voting_mode = season_data["Voting_Mode"].iloc[0]

is_rank_based = voting_mode == "rank"

if is_rank_based:
    voting_label = "Rank-Based"
else:
    voting_label = "Percentage-Based"


# --------------------------------------------------
# SEASON OVERVIEW
# --------------------------------------------------

st.header(f"Season {selected_season} Overview")

# Calculate season-level coverage statistics.
contestant_count = season_data["Contestant"].nunique()

weeks_available = season_data["Week"].nunique()

total_estimates = len(season_data)

# Display four overview metrics.
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Voting Method", voting_label)

with col2:
    st.metric("Contestants", contestant_count)

with col3:
    st.metric("Weeks Analyzed", weeks_available)

with col4:
    st.metric("Fan Support Estimates", total_estimates)


# --------------------------------------------------
# EXPLAIN THE VOTING MEASUREMENT
# --------------------------------------------------

if is_rank_based:

    st.caption(
        "Estimated fan support is expressed as a rank. "
        "Under the current interpretation, lower ranks "
        "indicate stronger estimated audience support."
    )

else:

    st.caption(
        "Estimated fan support is expressed as a share "
        "of the total estimated audience votes each week. "
        "Higher percentages indicate stronger estimated "
        "audience support."
    )

st.divider()


# --------------------------------------------------
# WEEKLY ESTIMATED FAN SUPPORT
# --------------------------------------------------

st.header("Weekly Estimated Fan Support")

st.write(
    "Explore how estimated audience support changes "
    "throughout the competition. Select celebrities "
    "to compare their voting journeys."
)


# --------------------------------------------------
# CONTESTANT SELECTION
# --------------------------------------------------

# Create an alphabetical list of contestants.
contestant_names = sorted(
    season_data["Contestant"].unique()
)

# Default to the contestants with estimates
# in the latest available competition week.
latest_week = season_data["Week"].max()

default_contestants = sorted(
    season_data.loc[
        season_data["Week"] == latest_week,
        "Contestant"
    ].unique()
)[:5]

# Allow visitors to compare multiple contestants.
selected_contestants = st.multiselect(
    "Select Celebrities to Compare",
    options=contestant_names,
    default=default_contestants,
    key=f"fan_contestants_{selected_season}"
)

# Allow visitors to display estimation uncertainty.
show_uncertainty = st.checkbox(
    "Show Estimation Uncertainty",
    value=False
)


# --------------------------------------------------
# PREPARE CHART DATA
# --------------------------------------------------

chart_data = season_data[
    season_data["Contestant"].isin(
        selected_contestants
    )
].copy()

# Sort records chronologically.
chart_data = chart_data.sort_values(
    ["Contestant", "Week"]
)

# Convert values into the appropriate display units.
if is_rank_based:

    chart_data["Fan_Support_Display"] = (
        chart_data["Est_Fan_Support"]
    )

    chart_data["Uncertainty_Display"] = (
        chart_data["Est_Fan_Uncertainty"]
    )

    y_axis_label = "Estimated Fan Rank"
    hover_format = ":.2f"

else:

    # Convert proportions into percentages.
    chart_data["Fan_Support_Display"] = (
        chart_data["Est_Fan_Support"] * 100
    )

    chart_data["Uncertainty_Display"] = (
        chart_data["Est_Fan_Uncertainty"] * 100
    )

    y_axis_label = "Estimated Fan Vote Share (%)"
    hover_format = ":.2f"


# --------------------------------------------------
# CREATE FAN SUPPORT CHART
# --------------------------------------------------

if chart_data.empty:

    st.info(
        "Select at least one celebrity to display "
        "their estimated fan support."
    )

else:

    # Use a DWTS-inspired color palette.
    chart_colors = [
        GOLD,
        PURPLE,
        "#E89AC7",
        "#60A5FA",
        "#34D399",
        "#FB923C",
        "#C4B5FD",
        "#F87171",
        "#67E8F9",
        "#A3E635",
        "#F5F0FF",
        "#F472B6",
        "#94A3B8",
        "#FBBF24",
        "#818CF8",
        "#2DD4BF"
    ]

    # Preserve missing weeks as gaps rather than
    # drawing lines across unavailable estimates.
    all_weeks = range(
        int(season_data["Week"].min()),
        int(season_data["Week"].max()) + 1
    )

    chart_data = (
        chart_data
        .set_index(["Contestant", "Week"])
        .reindex(
            pd.MultiIndex.from_product(
                [selected_contestants, all_weeks],
                names=["Contestant", "Week"]
            )
        )
        .reset_index()
    )

    fig = px.line(
        chart_data,
        x="Week",
        y="Fan_Support_Display",
        color="Contestant",
        markers=True,
        error_y=(
            "Uncertainty_Display"
            if show_uncertainty
            else None
        ),
        color_discrete_sequence=chart_colors,
        labels={
            "Week": "Competition Week",
            "Fan_Support_Display": y_axis_label,
            "Contestant": "Celebrity",
            "Judge_Score": "Judges' Score",
            "Uncertainty_Display": "Estimation Uncertainty"
        },
        hover_data={
            "Fan_Support_Display": hover_format,
            "Judge_Score": ":.2f",
            "Uncertainty_Display": ":.2f"
        }
    )

    # Style the lines and markers.
    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=8),
        connectgaps=False
    )

    # Display whole-number competition weeks.
    fig.update_xaxes(dtick=1)

    # Reverse rank-based charts so that stronger
    # estimated ranks appear toward the top.
    if is_rank_based:

        fig.update_yaxes(
            autorange="reversed"
        )

    else:

        fig.update_yaxes(
            ticksuffix="%",
            rangemode="tozero"
        )

    # Customize the chart layout.
    fig.update_layout(
        height=500,
        hovermode="closest",
        legend_title_text="Celebrity",
        margin=dict(
            l=20,
            r=20,
            t=30,
            b=20
        )
    )

    # Display the interactive chart.
    st.plotly_chart(
        fig,
        use_container_width=True
    )


# --------------------------------------------------
# CHART INTERPRETATION
# --------------------------------------------------

if is_rank_based:

    st.caption(
        "Lower estimated ranks represent stronger "
        "estimated audience support under our current "
        "interpretation. The number of competing "
        "contestants changes throughout the season."
    )

else:

    st.caption(
        "Percentages represent each celebrity's "
        "estimated share of audience votes for that "
        "week, rather than the actual number of votes."
    )

if show_uncertainty:

    st.caption(
        "Error bars display the supplied estimation "
        "uncertainty values above and below each estimate. "
        "These should not be interpreted as confidence "
        "intervals without confirming the original "
        "model methodology."
    )

st.divider()

# --------------------------------------------------
# WEEKLY FAN SUPPORT LEADERBOARD
# --------------------------------------------------

st.header("Weekly Fan Support Leaderboard")

st.write(
    "Explore how contestants compare in estimated "
    "audience support during a specific competition week."
)


# --------------------------------------------------
# SELECT COMPETITION WEEK
# --------------------------------------------------

# Only include weeks with available estimates.
available_weeks = sorted(
    season_data["Week"].unique()
)

selected_week = st.selectbox(
    "Select a Competition Week",
    options=available_weeks,
    index=len(available_weeks) - 1,
    format_func=lambda week: f"Week {week}",
    key=f"leaderboard_week_{selected_season}"
)

# Filter the data to the selected week.
weekly_data = season_data[
    season_data["Week"] == selected_week
].copy()


# --------------------------------------------------
# PREPARE LEADERBOARD DATA
# --------------------------------------------------

if is_rank_based:

    # Lower estimated ranks indicate stronger support.
    weekly_data["Fan_Support_Display"] = (
        weekly_data["Est_Fan_Support"]
    )

    weekly_data = weekly_data.sort_values(
        "Fan_Support_Display",
        ascending=True
    )

    leaderboard_label = "Estimated Fan Rank"

else:

    # Convert estimated vote shares into percentages.
    weekly_data["Fan_Support_Display"] = (
        weekly_data["Est_Fan_Support"] * 100
    )

    # Higher percentages indicate stronger support.
    weekly_data = weekly_data.sort_values(
        "Fan_Support_Display",
        ascending=False
    )

    leaderboard_label = "Estimated Fan Vote Share (%)"


# --------------------------------------------------
# WEEKLY FAN SUPPORT HIGHLIGHTS
# --------------------------------------------------

# Retrieve the contestant with the strongest estimate.
top_contestant = weekly_data.iloc[0]

top_support = top_contestant["Fan_Support_Display"]

# Format the estimate according to the voting method.
if is_rank_based:
    formatted_support = f"{top_support:.2f}"
else:
    formatted_support = f"{top_support:.2f}%"

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Highest Estimated Support",
        top_contestant["Contestant"]
    )

with col2:
    st.metric(
        leaderboard_label,
        formatted_support
    )

with col3:
    st.metric(
        "Contestants This Week",
        len(weekly_data)
    )


# --------------------------------------------------
# CREATE LEADERBOARD CHART
# --------------------------------------------------

# Highlight the contestant with the strongest estimate.
weekly_data["Highlight"] = PURPLE
weekly_data.loc[
    weekly_data.index[0],
    "Highlight"
] = GOLD

fig_leaderboard = px.bar(
    weekly_data,
    x="Fan_Support_Display",
    y="Contestant",
    orientation="h",
    text="Fan_Support_Display",
    labels={
        "Fan_Support_Display": leaderboard_label,
        "Contestant": "Celebrity",
        "Judge_Score": "Judges' Score"
    },
    hover_data={
        "Fan_Support_Display": ":.2f",
        "Judge_Score": ":.2f"
    }
)

# Apply our gold and purple color palette.
fig_leaderboard.update_traces(
    marker_color=weekly_data["Highlight"].tolist(),
    texttemplate=(
        "%{x:.2f}"
        if is_rank_based
        else "%{x:.2f}%"
    ),
    textposition="outside",
    cliponaxis=False
)

# Display the strongest estimated support at the top.
fig_leaderboard.update_yaxes(
    autorange="reversed",
    categoryorder="array",
    categoryarray=weekly_data["Contestant"].tolist()
)

# Adjust the axis for the selected voting method.
if is_rank_based:

    fig_leaderboard.update_xaxes(
        rangemode="tozero"
    )

else:

    fig_leaderboard.update_xaxes(
        ticksuffix="%",
        rangemode="tozero"
    )

# Scale chart height to the number of contestants.
fig_leaderboard.update_layout(
    height=max(350, len(weekly_data) * 40 + 100),
    showlegend=False,
    margin=dict(
        l=20,
        r=70,
        t=30,
        b=20
    )
)

st.plotly_chart(
    fig_leaderboard,
    use_container_width=True
)


# --------------------------------------------------
# LEADERBOARD INTERPRETATION
# --------------------------------------------------

if is_rank_based:

    st.caption(
        "Contestants are ordered from strongest to "
        "weakest estimated fan support. Shorter bars "
        "represent better estimated ranks."
    )

else:

    st.caption(
        "Contestants are ordered from highest to "
        "lowest estimated fan vote share. Longer bars "
        "represent stronger estimated audience support."
    )

st.caption(
    "The gold bar highlights the strongest point "
    "estimate, not a confirmed audience voting winner. "
    "Estimation uncertainty may affect these rankings."
)

st.divider()

# --------------------------------------------------
# JUDGES VS. FANS
# --------------------------------------------------

st.header("Judges vs. Fans")

st.write(
    "Do the judges and the audience agree? Explore "
    "the relationship between judges' scores and "
    "estimated fan support."
)

st.caption(
    f"Season {selected_season} | Week {selected_week} "
    "| Change the competition week using the "
    "leaderboard selector above."
)


# --------------------------------------------------
# PREPARE SCATTER PLOT DATA
# --------------------------------------------------

# Reuse the data from the selected leaderboard week.
scatter_data = weekly_data.copy()

# Identify the contestant with the strongest
# estimated fan support.
fan_favorite = top_contestant["Contestant"]

# Create a highlight category for chart colors.
scatter_data["Support_Category"] = (
    "Other Contestants"
)

scatter_data.loc[
    scatter_data["Contestant"] == fan_favorite,
    "Support_Category"
] = "Highest Estimated Support"

# Calculate weekly medians for the reference lines.
median_judge_score = scatter_data[
    "Judge_Score"
].median()

median_fan_support = scatter_data[
    "Fan_Support_Display"
].median()


# --------------------------------------------------
# CHART DISPLAY OPTIONS
# --------------------------------------------------

# Allow visitors to display celebrity names
# directly on the chart.
show_names = st.checkbox(
    "Show Celebrity Names",
    value=True,
    key="scatter_show_names"
)


# --------------------------------------------------
# CREATE SCATTER PLOT
# --------------------------------------------------

fig_scatter = px.scatter(
    scatter_data,
    x="Judge_Score",
    y="Fan_Support_Display",
    color="Support_Category",
    text="Contestant" if show_names else None,
    hover_name="Contestant",
    color_discrete_map={
        "Highest Estimated Support": GOLD,
        "Other Contestants": PURPLE
    },
    labels={
        "Judge_Score": "Judges' Score",
        "Fan_Support_Display": leaderboard_label,
        "Support_Category": "Contestants"
    },
    hover_data={
        "Judge_Score": ":.2f",
        "Fan_Support_Display": ":.2f",
        "Support_Category": False
    }
)

# Style the individual contestant markers.
fig_scatter.update_traces(
    marker=dict(
        size=14,
        opacity=0.9,
        line=dict(
            width=1,
            color="#F5F0FF"
        )
    ),
    textposition="top center",
    textfont=dict(size=12),
    cliponaxis=False
)


# --------------------------------------------------
# ADD MEDIAN REFERENCE LINES
# --------------------------------------------------

# Divide the chart into higher and lower
# judges' scores.
fig_scatter.add_vline(
    x=median_judge_score,
    line_dash="dash",
    line_color="#9CA3AF",
    opacity=0.6
)

# Divide the chart into stronger and weaker
# estimated fan support.
fig_scatter.add_hline(
    y=median_fan_support,
    line_dash="dash",
    line_color="#9CA3AF",
    opacity=0.6
)


# --------------------------------------------------
# FORMAT CHART AXES
# --------------------------------------------------

if is_rank_based:

    # Lower ranks appear toward the top.
    fig_scatter.update_yaxes(
        autorange="reversed"
    )

else:

    # Display estimated vote shares as percentages.
    fig_scatter.update_yaxes(
        ticksuffix="%"
    )


# --------------------------------------------------
# STYLE AND DISPLAY CHART
# --------------------------------------------------

fig_scatter.update_layout(
    height=550,
    legend_title_text="",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="left",
        x=0
    ),
    margin=dict(
        l=30,
        r=50,
        t=60,
        b=30
    )
)

st.plotly_chart(
    fig_scatter,
    use_container_width=True
)


# --------------------------------------------------
# EXPLAIN CHART INTERPRETATION
# --------------------------------------------------

st.caption(
    "Dashed reference lines represent the median "
    "judges' score and median estimated fan support "
    "for the selected competition week."
)

with st.expander("How to Interpret This Chart"):

    st.markdown(
        """
        - **Upper left:** Stronger estimated fan support
          despite lower judges' scores.

        - **Upper right:** Stronger estimated fan support
          and higher judges' scores.

        - **Lower left:** Weaker estimated fan support
          and lower judges' scores.

        - **Lower right:** Higher judges' scores
          despite weaker estimated fan support.
        """
    )

    st.write(
        "These comparisons are relative to the "
        "contestants in the selected week. Fan support "
        "is estimated rather than officially reported."
    )

st.divider()

# --------------------------------------------------
# SEASON-WIDE FAN POPULARITY
# --------------------------------------------------

st.header("Season-Wide Fan Popularity")

st.write(
    "Discover which celebrities consistently received "
    "strong estimated audience support throughout "
    "their time in the competition."
)


# --------------------------------------------------
# CALCULATE RELATIVE FAN SUPPORT
# --------------------------------------------------

# Create a separate dataset for season-wide analysis.
popularity_data = season_data.copy()

# Count contestants with estimates in each week.
popularity_data["Weekly_Contestants"] = (
    popularity_data
    .groupby("Week")["Contestant"]
    .transform("nunique")
)

# Rank contestants relative to their weekly competitors.
# Lower estimated ranks are treated as stronger support,
# while higher estimated vote shares are stronger.
popularity_data["Weekly_Fan_Rank"] = (
    popularity_data
    .groupby("Week")["Est_Fan_Support"]
    .rank(
        method="average",
        ascending=is_rank_based
    )
)

# Exclude weeks with only one contestant because
# there is no meaningful relative comparison.
popularity_data = popularity_data[
    popularity_data["Weekly_Contestants"] > 1
].copy()

# Normalize weekly standings to a 0-100 scale.
# 100 represents the strongest weekly point estimate.
# 0 represents the weakest weekly point estimate.
popularity_data["Relative_Fan_Support"] = (
    100 * (
        1 - (
            popularity_data["Weekly_Fan_Rank"] - 1
        ) / (
            popularity_data["Weekly_Contestants"] - 1
        )
    )
)


# --------------------------------------------------
# SUMMARIZE CONTESTANT POPULARITY
# --------------------------------------------------

popularity_summary = (
    popularity_data
    .groupby("Contestant")
    .agg(
        Average_Relative_Support=(
            "Relative_Fan_Support", "mean"
        ),
        Weeks_Analyzed=("Week", "nunique"),
        Best_Relative_Support=(
            "Relative_Fan_Support", "max"
        )
    )
    .reset_index()
)


# --------------------------------------------------
# FILTER BY MINIMUM WEEKS
# --------------------------------------------------

if popularity_summary.empty:

    st.info(
        "There are not enough estimates to compare "
        "season-wide fan popularity."
    )

else:

    # Allow visitors to exclude contestants with
    # very few weeks of available estimates.
    max_weeks = int(
        popularity_summary["Weeks_Analyzed"].max()
    )

    if max_weeks > 1:

        minimum_weeks = st.slider(
            "Minimum Weeks Analyzed",
            min_value=1,
            max_value=max_weeks,
            value=min(3, max_weeks),
            key=f"popularity_min_weeks_{selected_season}"
        )

    else:

        minimum_weeks = 1

    popularity_summary = popularity_summary[
        popularity_summary["Weeks_Analyzed"]
        >= minimum_weeks
    ].sort_values(
        "Average_Relative_Support",
        ascending=False
    )


    # --------------------------------------------------
    # DISPLAY POPULARITY HIGHLIGHTS
    # --------------------------------------------------

    season_favorite = popularity_summary.iloc[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Highest Average Relative Support",
            season_favorite["Contestant"]
        )

    with col2:
        st.metric(
            "Relative Support Score",
            f"{season_favorite['Average_Relative_Support']:.1f}/100"
        )

    with col3:
        st.metric(
            "Weeks Analyzed",
            int(season_favorite["Weeks_Analyzed"])
        )


    # --------------------------------------------------
    # CREATE POPULARITY CHART
    # --------------------------------------------------

    popularity_colors = [
        GOLD if i == 0 else PURPLE
        for i in range(len(popularity_summary))
    ]

    fig_popularity = px.bar(
        popularity_summary,
        x="Average_Relative_Support",
        y="Contestant",
        orientation="h",
        text="Average_Relative_Support",
        labels={
            "Average_Relative_Support":
                "Average Relative Fan Support",
            "Contestant": "Celebrity",
            "Weeks_Analyzed": "Weeks Analyzed",
            "Best_Relative_Support":
                "Best Weekly Relative Support"
        },
        hover_data={
            "Average_Relative_Support": ":.1f",
            "Weeks_Analyzed": True,
            "Best_Relative_Support": ":.1f"
        }
    )

    fig_popularity.update_traces(
        marker_color=popularity_colors,
        texttemplate="%{x:.1f}",
        textposition="outside",
        cliponaxis=False
    )

    fig_popularity.update_yaxes(
        autorange="reversed",
        categoryorder="array",
        categoryarray=(
            popularity_summary["Contestant"].tolist()
        )
    )

    fig_popularity.update_xaxes(
        range=[0, 100],
        dtick=20
    )

    fig_popularity.update_layout(
        height=max(
            350,
            len(popularity_summary) * 40 + 100
        ),
        showlegend=False,
        margin=dict(
            l=20,
            r=70,
            t=30,
            b=20
        )
    )

    st.plotly_chart(
        fig_popularity,
        use_container_width=True
    )


# --------------------------------------------------
# EXPLAIN RELATIVE FAN SUPPORT
# --------------------------------------------------

with st.expander("How Is Relative Fan Support Calculated?"):

    st.write(
        "Contestants are ranked by their estimated fan "
        "support within each competition week. Their "
        "weekly standings are then converted into a "
        "standardized score between 0 and 100."
    )

    st.latex(
        r"100 \times \left(1 - "
        r"\frac{r-1}{n-1}\right)"
    )

    st.markdown(
        """
        - **r:** Contestant's relative weekly rank.
        - **n:** Number of contestants with estimates.
        - **100:** Strongest estimated weekly support.
        - **50:** Middle of the competing group.
        - **0:** Weakest estimated weekly support.
        """
    )

    st.write(
        "The season-wide score is the average of "
        "these weekly scores across the contestant's "
        "available competition weeks."
    )

    st.write(
        "This is a dashboard-derived comparison metric, "
        "not an estimated vote percentage or an official "
        "Dancing with the Stars statistic."
    )

st.caption(
    "Relative support scores account for changing cast "
    "sizes, but do not account for estimation uncertainty "
    "or differences in the strength of competing groups. "
    "Contestants may also have different numbers of "
    "available competition weeks."
)

st.divider()

# --------------------------------------------------
# METHODOLOGY AND DATA LIMITATIONS
# --------------------------------------------------

st.header("Behind the Numbers")

st.write(
    "Understanding the data, voting systems, and "
    "limitations behind our estimated fan support analysis."
)


# --------------------------------------------------
# DATA COVERAGE
# --------------------------------------------------

with st.expander("Data Sources and Coverage"):

    st.write(
        "This dashboard uses historical competition data "
        "from the 2026 Mathematical Contest in Modeling "
        "(MCM), Problem C: Data With The Stars, along "
        "with a separate dataset of estimated fan support."
    )

    st.markdown(
        """
        - **Competition data:** Seasons 1–35.
        - **Estimated fan support:** Seasons 1–34.
        - **Season 35:** Competition data is available,
          but fan support estimates have not yet been
          calculated.
        """
    )

    st.write(
        "Some competition weeks may not have available "
        "fan support estimates. Missing estimates are "
        "not replaced with fabricated values."
    )


# --------------------------------------------------
# VOTING SYSTEMS
# --------------------------------------------------

with st.expander("Understanding the Voting Systems"):

    st.subheader("Rank-Based Voting")

    st.write(
        "Seasons 1–2 and 28–34 are classified as "
        "rank-based in the estimated fan support dataset."
    )

    st.write(
        "Under our current interpretation, lower "
        "estimated fan ranks represent stronger "
        "audience support."
    )

    st.subheader("Percentage-Based Voting")

    st.write(
        "Seasons 3–27 are classified as percentage-based "
        "in the estimated fan support dataset."
    )

    st.write(
        "Estimated fan support represents a proportion "
        "of the total estimated audience votes for "
        "a competition week. Higher percentages "
        "represent stronger estimated support."
    )

    st.write(
        "Raw ranks and percentages are different "
        "measurements and should not be directly "
        "compared across voting systems."
    )


# --------------------------------------------------
# ESTIMATION UNCERTAINTY
# --------------------------------------------------

with st.expander("Understanding Estimation Uncertainty"):

    st.write(
        "The fan support dataset includes an uncertainty "
        "value alongside each estimated support value."
    )

    st.write(
        "The weekly fan support chart allows visitors "
        "to visualize these values using error bars."
    )

    st.write(
        "Larger uncertainty values produce wider error "
        "bars. The precise statistical interpretation "
        "requires confirmation of the original "
        "estimation methodology."
    )

    st.write(
        "These error bars should not be interpreted "
        "as formal confidence intervals."
    )


# --------------------------------------------------
# ANALYTICAL LIMITATIONS
# --------------------------------------------------

with st.expander("Limitations and Responsible Interpretation"):

    st.markdown(
        """
        - Fan support estimates are not officially
          released audience voting results.

        - Estimated rankings may differ from actual
          audience voting preferences.

        - Some competition weeks have missing estimates.

        - Relative fan support scores are derived
          comparison metrics, not vote percentages.

        - Contestants compete for different numbers
          of weeks and against changing groups.

        - Season-wide popularity rankings do not
          account for estimation uncertainty.

        - Relationships between judges' scores and
          estimated fan support do not establish
          causation.

        - The original fan support estimation
          methodology requires further verification.
        """
    )

st.divider()

st.caption(
    "Dancing with the Data | Fan Voting Analysis"
)
# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

render_bottom_navigation("Fan Voting Analysis")