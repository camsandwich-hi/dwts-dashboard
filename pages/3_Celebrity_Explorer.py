
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

# Streamlit creates our interactive dashboard.
import streamlit as st

# Pandas helps us load and analyze the DWTS dataset.
import pandas as pd

# Import our shared professional dancer name cleaning function.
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
    page_title="Celebrity Explorer | Dancing with the Data",
    page_icon=":material/star:",
    layout="wide"
)


# Display shared top navigation.
render_top_navigation("Celebrity Explorer")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# Cache the dataset so it does not need to be reloaded
# every time a visitor interacts with the page.
@st.cache_data
def load_data():
    return load_dwts_data()


# Load the DWTS dataset.
df = load_data()

# Standardize professional dancer names using
# our existing shared cleaning function.
df["pro_name"] = clean_professional_names(
    df["ballroom_partner"]
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

# Display a gold section label to match our
# Dancing with the Stars-inspired branding.
st.markdown(
    "<p style='color: #D4AF37; font-weight: 700; "
    "letter-spacing: 3px; margin-bottom: 0;'>"
    "BEHIND THE SPOTLIGHT"
    "</p>",
    unsafe_allow_html=True
)

# Main page title.
st.title("Celebrity Explorer")

# Explain what visitors can explore on this page.
st.write(
    "Discover the celebrities who stepped onto the ballroom floor. "
    "Explore their professional partnerships, competition results, "
    "and journeys through Dancing with the Stars."
)

st.divider()


# --------------------------------------------------
# CELEBRITY SELECTION
# --------------------------------------------------

# Let visitors decide whether to find a celebrity
# by season or by professional dancer.
search_method = st.radio(
    "Find a Celebrity By:",
    ["Season", "Professional Dancer"],
    horizontal=True
)


# --------------------------------------------------
# FILTER BY SEASON
# --------------------------------------------------

if search_method == "Season":

    # Create a list of available seasons.
    # Reverse the order so the newest season appears first.
    available_seasons = sorted(
        df["season"].dropna().unique(),
        reverse=True
    )

    # Let visitors select a season.
    selected_season = st.selectbox(
        "Select a Season",
        available_seasons
    )

    # Keep only contestants who competed in that season.
    filtered_data = df[
        df["season"] == selected_season
    ].copy()


# --------------------------------------------------
# FILTER BY PROFESSIONAL DANCER
# --------------------------------------------------

else:

    # Create an alphabetical list of professional dancers.
    professional_dancers = sorted(
        df["pro_name"].dropna().unique()
    )

    # Let visitors select a professional dancer.
    selected_pro = st.selectbox(
        "Select a Professional Dancer",
        professional_dancers
    )

    # Keep only contestants who partnered
    # with the selected professional dancer.
    filtered_data = df[
        df["pro_name"] == selected_pro
    ].copy()


# --------------------------------------------------
# SELECT CELEBRITY
# --------------------------------------------------

# Create an alphabetical list of celebrities
# matching the selected season or professional.
celebrity_names = sorted(
    filtered_data["celebrity_name"].dropna().unique()
)

# Let visitors choose a celebrity from the filtered list.
selected_celebrity = st.selectbox(
    "Select a Celebrity",
    celebrity_names
)

# Keep only the selected celebrity's record.
celebrity_data = filtered_data[
    filtered_data["celebrity_name"] == selected_celebrity
].copy()

# Display the selected celebrity's name.
st.subheader(selected_celebrity)


# --------------------------------------------------
# CELEBRITY PROFILE OVERVIEW
# --------------------------------------------------

# Each row represents a celebrity's participation
# in a particular season of Dancing with the Stars.
# Select the first matching record.
profile = celebrity_data.iloc[0]

# Retrieve the celebrity's season.
season = profile["season"]

# Retrieve the celebrity's professional partner.
professional_partner = profile["pro_name"]

# Retrieve the celebrity's final placement.
# The correct dataset column is "placement",
# NOT "placement_final".
placement = profile["placement"]


# --------------------------------------------------
# FORMAT FINAL PLACEMENT
# --------------------------------------------------

# Convert numerical placements into readable labels.
# Examples:
# 1 -> 1st Place
# 2 -> 2nd Place
# 3 -> 3rd Place
# 11 -> 11th Place
def format_placement(place):

    # Return N/A when the placement is missing.
    if pd.isna(place):
        return "N/A"

    # Convert the placement to an integer.
    place = int(place)

    # Numbers ending in 11, 12, or 13 use "th".
    if 10 <= place % 100 <= 20:
        suffix = "th"

    # Other numbers use their usual suffix.
    else:
        suffix = {
            1: "st",
            2: "nd",
            3: "rd"
        }.get(place % 10, "th")

    # Return the formatted placement.
    return f"{place}{suffix} Place"


# --------------------------------------------------
# DETERMINE COMPETITION RESULT
# --------------------------------------------------

# Retrieve the actual competition result from the dataset.
result = profile["results"]

# Use descriptive labels for the winner and runner-up.
if pd.notna(placement) and int(placement) == 1:
    competition_status = "Winner"

elif pd.notna(placement) and int(placement) == 2:
    competition_status = "Runner-Up"

# Display the actual result, including elimination
# weeks, final placements, and withdrawals.
elif pd.notna(result) and str(result).strip():
    competition_status = str(result).strip()

# If the result is missing, use the final placement.
else:
    competition_status = format_placement(placement)
# --------------------------------------------------
# DISPLAY CELEBRITY PROFILE CARDS
# --------------------------------------------------

# Create four columns for the celebrity's
# main competition statistics.
col1, col2, col3, col4 = st.columns(4)

# Card 1: Season
with col1:
    st.metric(
        "Season",
        f"Season {season}"
    )

# Card 2: Professional Partner
with col2:
    st.metric(
        "Professional Partner",
        professional_partner
    )

# Card 3: Final Placement
with col3:
    st.metric(
        "Final Placement",
        format_placement(placement)
    )

# Card 4: Competition Result
with col4:
    st.metric(
        "Competition Result",
        competition_status
    )


# --------------------------------------------------
# WEEKLY JUDGES' SCORES
# --------------------------------------------------

# Plotly creates interactive charts for our dashboard.
import plotly.express as px

st.divider()

st.subheader("Weekly Judges' Scores")

st.write(
    "Follow the celebrity's scoring journey throughout "
    "their season of Dancing with the Stars."
)

# Create a list to store each week's scoring information.
weekly_scores = []

# The dataset contains scoring columns for up to 11 weeks.
for week in range(1, 12):

    # Build the four judge score column names for this week.
    judge_columns = [
        f"week{week}_judge{judge}_score"
        for judge in range(1, 5)
    ]

    # Convert the selected celebrity's judge scores to numbers.
    # Missing values become NaN instead of causing errors.
    scores = pd.to_numeric(
        profile[judge_columns],
        errors="coerce"
    )

    # Remove missing scores and zero placeholders.
    valid_scores = scores[
        scores.notna() & (scores > 0)
    ]

    # Only include weeks where the celebrity received a score.
    if not valid_scores.empty:

        # Calculate the average recorded judge score.
        average_score = valid_scores.mean()

        # Store this week's information for the chart.
        weekly_scores.append({
            "Week": week,
            "Average Judge Score": average_score
        })


# --------------------------------------------------
# DISPLAY WEEKLY SCORING CHART
# --------------------------------------------------

if weekly_scores:

    # Convert the weekly scoring information into a DataFrame.
    weekly_df = pd.DataFrame(weekly_scores)

    # Create an interactive line chart.
    fig = px.line(
        weekly_df,
        x="Week",
        y="Average Judge Score",
        markers=True,
        title=f"{selected_celebrity}'s Scoring Journey"
    )

    # Customize the chart to match our DWTS theme.
    fig.update_traces(
        line_color="#D4AF37",
        marker=dict(
            size=10,
            color="#D4AF37"
        ),
        line_width=3
    )

    # Improve chart labels and appearance.
    fig.update_layout(
        xaxis_title="Competition Week",
        yaxis_title="Average Judge Score",
        xaxis=dict(
            tickmode="linear",
            dtick=1
        ),
        hovermode="x unified",
        margin=dict(t=60, b=30)
    )

    # Display the chart using the page's full width.
    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Explain how the weekly averages are calculated.
    st.caption(
        "Scores represent the average of available judges' "
        "scores for each week. Recorded values may include "
        "bonus points or averaged performances. "
        "Missing scores and zero placeholders are excluded."
    )

else:

    # Display a message if the celebrity has no valid scores.
    st.info(
        "No weekly judges' scores are available "
        "for this celebrity."
    )


# --------------------------------------------------
# BEYOND THE BALLROOM
# --------------------------------------------------

# Add a section for information about the celebrity
# outside of their Dancing with the Stars performance.
st.divider()

st.subheader("Beyond the Ballroom")

st.write(
    "Get to know the celebrity beyond their performances "
    "on the dance floor."
)

# Retrieve background information from the selected record.
celebrity_industry = profile["celebrity_industry"]
celebrity_age = profile["celebrity_age_during_season"]
celebrity_state = profile["celebrity_homestate"]
celebrity_country = profile["celebrity_homecountry/region"]


# Format missing information so the page displays
# N/A instead of showing NaN or an empty value.
def display_value(value):
    if pd.isna(value) or str(value).strip() == "":
        return "N/A"

    return str(value)


# Format the age without a decimal point.
if pd.notna(celebrity_age):
    age_display = str(int(celebrity_age))
else:
    age_display = "N/A"


# Display background information in four columns.
info1, info2, info3, info4 = st.columns(4)

with info1:
    st.metric(
        "Industry",
        display_value(celebrity_industry)
    )

with info2:
    st.metric(
        "Age During Season",
        age_display
    )

with info3:
    st.metric(
        "Home State",
        display_value(celebrity_state)
    )

with info4:
    st.metric(
        "Home Country / Region",
        display_value(celebrity_country)
    )


# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

render_bottom_navigation("Celebrity Explorer")
