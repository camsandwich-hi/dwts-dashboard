
# --------------------------------------------------
# IMPORT LIBRARIES
# --------------------------------------------------

import streamlit as st


# --------------------------------------------------
# DASHBOARD PAGE DIRECTORY
# --------------------------------------------------

# Store all explorer pages in one central location.
# This makes it easier to maintain navigation.
PAGES = {
    "Season Explorer":
        "pages/1_Season_Explorer.py",

    "Professional Dancer Explorer":
        "pages/2_Professional_Dancer_Explorer.py",

    "Celebrity Explorer":
        "pages/3_Celebrity_Explorer.py",

    "Head-to-Head Comparison":
        "pages/4_Head_to_Head.py",

    "Records & Statistics":
        "pages/5_Records_and_Statistics.py",

    "Fan Voting Analysis":
        "pages/6_Fan_Voting_Analysis.py"
}


# --------------------------------------------------
# TOP NAVIGATION
# --------------------------------------------------

def render_top_navigation(current_page):

    # Create space for the home link and page menu.
    home_col, menu_col = st.columns([1, 2])

    with home_col:

        st.page_link(
            "app.py",
            label="Home",
            icon=":material/home:"
        )

    with menu_col:

        # Display links to all other explorer pages.
        with st.popover(
            "Explore Pages",
            icon=":material/menu:",
            use_container_width=True
        ):

            for title, path in PAGES.items():

                # Exclude the page currently being viewed.
                if title != current_page:

                    st.page_link(
                        path,
                        label=title,
                        icon=":material/arrow_forward:"
                    )

    st.divider()


# --------------------------------------------------
# BOTTOM NAVIGATION
# --------------------------------------------------

def render_bottom_navigation(current_page):

    st.divider()

    st.markdown(
        """
        <p style="
            color: #D4AF37;
            font-size: 0.9rem;
            font-weight: 700;
            letter-spacing: 4px;
            text-transform: uppercase;
        ">
            KEEP EXPLORING
        </p>
        """,
        unsafe_allow_html=True
    )

    st.header("There's More to the Ballroom")

    st.write(
        "Continue exploring the stories and "
        "statistics behind Dancing with the Stars."
    )

    # Exclude the current page from navigation.
    other_pages = [
        (title, path)
        for title, path in PAGES.items()
        if title != current_page
    ]

    # Include the homepage and five other explorers.
    destinations = [
        ("Back to Home", "app.py")
    ] + other_pages

    # Arrange the six links into two rows.
    for start in range(0, len(destinations), 3):

        columns = st.columns(3)

        for column, destination in zip(
            columns,
            destinations[start:start + 3]
        ):

            title, path = destination

            with column:

                with st.container(border=True):

                    st.page_link(
                        path,
                        label=title,
                        icon=(
                            ":material/home:"
                            if path == "app.py"
                            else ":material/arrow_forward:"
                        ),
                        use_container_width=True
                    )
