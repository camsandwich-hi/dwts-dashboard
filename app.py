
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

# Streamlit creates the interactive dashboard.
import streamlit as st

# Pandas loads and analyzes our DWTS dataset.
import pandas as pd

# Import our shared data loader and name cleaner.
from data_utils import load_dwts_data, clean_professional_names


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

# Configure the homepage browser tab and layout.
st.set_page_config(
    page_title="Dancing with the Data | Home",
    page_icon=":material/auto_awesome:",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# Cache the combined dataset to avoid reloading it
# every time a visitor interacts with the dashboard.
@st.cache_data
def load_data():
    return load_dwts_data()


# Load all available seasons.
df = load_data()

# Standardize professional dancer names.
df["pro_name"] = clean_professional_names(
    df["ballroom_partner"]
)

# Convert placements into numeric values.
# Invalid or missing placements become NaN.
df["numeric_placement"] = pd.to_numeric(
    df["placement"],
    errors="coerce"
)

# --------------------------------------------------
# DASHBOARD BRANDING
# --------------------------------------------------

# Add custom styling for the homepage.
# These styles use our established DWTS-inspired
# gold and dark-purple color palette.
st.markdown(
    """
    <style>

    /* Create more space around the homepage content. */
    .block-container {
        padding-top: 3rem;
        padding-bottom: 4rem;
    }

    /* Style the small gold section labels. */
    .gold-label {
        color: #D4AF37;
        font-size: 0.9rem;
        font-weight: 700;
        letter-spacing: 4px;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
    }

    /* Style the main homepage title. */
    .hero-title {
        font-size: clamp(3rem, 6vw, 5.5rem);
        font-weight: 800;
        line-height: 1.08;
        letter-spacing: -2px;
        color: #F5F0FF;
        margin-bottom: 1.2rem;
    }

    /* Highlight part of the homepage title in gold. */
    .gold-text {
        color: #D4AF37;
    }

    /* Style the introduction beneath the title. */
    .hero-description {
        color: #D9D2E5;
        font-size: 1.2rem;
        line-height: 1.8;
        max-width: 800px;
        margin-bottom: 1.5rem;
    }

    /* Create a subtle decorative gold divider. */
    .gold-divider {
        height: 2px;
        width: 100%;
        background: linear-gradient(
            90deg,
            #D4AF37,
            rgba(212, 175, 55, 0.15),
            transparent
        );
        margin: 2rem 0;
    }

    /* Style the description inside each explorer card. */
    .explorer-description {
        color: #C9C0D5;
        font-size: 1rem;
        line-height: 1.7;
        min-height: 5.5rem;
    }

    /* Style the small numbers above explorer titles. */
    .explorer-number {
        color: #D4AF37;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 2px;
    }

    /* Style the closing message. */
    .closing-message {
        text-align: center;
        color: #C9C0D5;
        font-size: 1.1rem;
        line-height: 1.8;
        padding: 1.5rem 0;
    }

    /* Give page navigation buttons a consistent style. */
    div.stPageLink a {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

# Introduce the dashboard with a dramatic title.
st.markdown(
    '<p class="gold-label">WELCOME TO THE BALLROOM</p>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero-title">
        Dancing with<br>
        <span class="gold-text">the Data.</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <p class="hero-description">
        Step beyond the spotlight and explore the numbers
        behind Dancing with the Stars. Discover unforgettable
        contestants, legendary professional dancers,
        competition records, and the scoring journeys
        that shaped the ballroom.
    </p>
    """,
    unsafe_allow_html=True
)

# Add a gold accent beneath the introduction.
st.markdown(
    '<div class="gold-divider"></div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# THE BALLROOM BY THE NUMBERS
# --------------------------------------------------

st.markdown(
    '<p class="gold-label">THE BALLROOM BY THE NUMBERS</p>',
    unsafe_allow_html=True
)

st.subheader("A Legacy of Competition")

st.write(
    "Explore the history captured in our Dancing "
    "with the Stars dataset."
)

# Calculate the number of unique seasons.
total_seasons = df["season"].nunique()

# Count celebrity-season appearances.
total_celebrities = len(
    df[["celebrity_name", "season"]].drop_duplicates()
)

# Count unique professional dancers.
total_professionals = df["pro_name"].nunique()

# Count different professionals with at least one win.
total_champions = df.loc[
    df["numeric_placement"] == 1,
    "pro_name"
].nunique()


# Display four overview statistics.
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Seasons",
        total_seasons
    )

with col2:
    st.metric(
        "Celebrity Entries",
        total_celebrities
    )

with col3:
    st.metric(
        "Professional Dancers",
        total_professionals
    )

with col4:
    st.metric(
        "Mirrorball Champions",
        total_champions
    )

st.markdown(
    '<div class="gold-divider"></div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# EXPLORE THE DASHBOARD
# --------------------------------------------------

st.markdown(
    '<p class="gold-label">YOUR BACKSTAGE PASS</p>',
    unsafe_allow_html=True
)

st.header("Explore the Ballroom")

st.write(
    "Choose where to begin. Each explorer offers "
    "a different way to discover the stories and "
    "statistics behind Dancing with the Stars."
)

st.write("")


# --------------------------------------------------
# EXPLORER CARD HELPER
# --------------------------------------------------

# Create a reusable function for navigation cards.
# This keeps all six explorer cards consistent.
def explorer_card(number, title, description, page_path):

    # Place the card content inside a bordered container.
    with st.container(border=True):

        # Display the section number in gold.
        st.markdown(
            f'<p class="explorer-number">{number}</p>',
            unsafe_allow_html=True
        )

        # Display the explorer title.
        st.subheader(title)

        # Display a short description.
        st.markdown(
            f'<p class="explorer-description">'
            f'{description}'
            f'</p>',
            unsafe_allow_html=True
        )

        # Create a clickable link to the Streamlit page.
        st.page_link(
            page_path,
            label="Explore",
            icon=":material/arrow_forward:",
            use_container_width=True
        )


# --------------------------------------------------
# FIRST ROW OF EXPLORER CARDS
# --------------------------------------------------

# Create three columns for the first three explorers.
col1, col2, col3 = st.columns(3)

with col1:

    explorer_card(
        "01 / THE COMPETITION",
        "Season Explorer",
        "Travel through DWTS history one season at a "
        "time. Explore contestants, final placements, "
        "weekly scores, and season highlights.",
        "pages/1_Season_Explorer.py"
    )

with col2:

    explorer_card(
        "02 / THE PROFESSIONALS",
        "Professional Dancer Explorer",
        "Discover the professional dancers behind "
        "the performances. Explore partnerships, "
        "career achievements, and competition history.",
        "pages/2_Professional_Dancer_Explorer.py"
    )

with col3:

    explorer_card(
        "03 / BEHIND THE SPOTLIGHT",
        "Celebrity Explorer",
        "Get to know the celebrities who entered "
        "the ballroom. Explore their backgrounds, "
        "professional partners, and scoring journeys.",
        "pages/3_Celebrity_Explorer.py"
    )


# --------------------------------------------------
# SECOND ROW OF EXPLORER CARDS
# --------------------------------------------------

# Add spacing between the two rows.
st.write("")

# Use three columns for the remaining explorers.
col4, col5, col6 = st.columns(3)

with col4:

    explorer_card(
        "04 / THE ULTIMATE SHOWDOWN",
        "Head-to-Head Comparison",
        "Put two celebrities or professional dancers "
        "side by side. Compare their competition "
        "statistics, scoring histories, and "
        "career achievements.",
        "pages/4_Head_to_Head.py"
    )

with col5:

    explorer_card(
        "05 / THE HALL OF FAME",
        "Records & Statistics",
        "Explore Mirrorball champions, top-scoring "
        "celebrities, experienced professionals, "
        "and scoring trends across DWTS history.",
        "pages/5_Records_and_Statistics.py"
    )

with col6:

    explorer_card(
        "06 / THE POWER OF THE AUDIENCE",
        "Fan Voting Analysis",
        "Explore estimated audience support, "
        "celebrity popularity, and the relationship "
        "between judges' scores and fan voting.",
        "pages/6_Fan_Voting_Analysis.py"
    )
# --------------------------------------------------
# CLOSING SECTION
# --------------------------------------------------

st.markdown(
    '<div class="gold-divider"></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="gold-label" style="text-align:center;">'
    'EVERY SEASON HAS A STORY'
    '</p>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="closing-message">
        Behind every perfect score, unforgettable routine,
        and Mirrorball Trophy is a story worth exploring.
        <br>
        Discover the data. Relive the competition.
    </div>
    """,
    unsafe_allow_html=True
)

# Explain the dataset's scope and sources.
st.caption(
    "Dancing with the Data is an independent educational "
    "dashboard built using historical competition data "
    "from the 2026 Mathematical Contest in Modeling "
    "(Problem C), supplemented with Season 35 competition "
    "results and judges' scores compiled from public sources."
)
