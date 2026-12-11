
# --------------------------------------------------
# DATA UTILITIES
# --------------------------------------------------

# Pandas helps us load, clean, and combine datasets.
import pandas as pd

# Path helps us locate files reliably across
# local development and Azure deployment.
from pathlib import Path


# --------------------------------------------------
# DATA FILE LOCATIONS
# --------------------------------------------------

# Locate the data folder relative to this Python file.
DATA_DIR = Path(__file__).resolve().parent / "data"

# Identify the original historical dataset.
HISTORICAL_DATA = DATA_DIR / "2026_MCM_Problem_C_Data.csv"


# --------------------------------------------------
# LOAD COMPETITION DATA
# --------------------------------------------------

def load_dwts_data() -> pd.DataFrame:
    """
    Load the original DWTS dataset and combine it
    with any additional season datasets.

    The original historical CSV remains unchanged.
    """

    # Load the original Seasons 1-34 dataset.
    historical_df = pd.read_csv(HISTORICAL_DATA)

    # Start a list containing the historical dataset.
    datasets = [historical_df]

    # Find additional season files, such as:
    # season_35.csv, season_36.csv, etc.
    additional_files = sorted(
        DATA_DIR.glob("season_*.csv")
    )

    # Load each additional season dataset.
    for file in additional_files:

        season_df = pd.read_csv(file)

        # Verify that the new dataset has the same
        # columns as the original historical dataset.
        if set(season_df.columns) != set(historical_df.columns):
            raise ValueError(
                f"{file.name} does not match the "
                "historical dataset structure."
            )

        # Match the original column order.
        season_df = season_df[historical_df.columns]

        # Add the new season to our list of datasets.
        datasets.append(season_df)

    # Combine all datasets into one DataFrame.
    combined_df = pd.concat(
        datasets,
        ignore_index=True
    )

    # Check for duplicate celebrity-season records.
    duplicates = combined_df.duplicated(
        subset=["celebrity_name", "season"]
    )

    if duplicates.any():
        raise ValueError(
            "Duplicate celebrity-season records detected."
        )

    return combined_df


# --------------------------------------------------
# LOAD ESTIMATED FAN SUPPORT DATA
# --------------------------------------------------

def load_fan_support_data() -> pd.DataFrame:
    """
    Load the estimated fan support dataset.

    These values are model estimates, not official
    audience voting totals.
    """

    return pd.read_csv(
        DATA_DIR / "estimated_fan_votes.csv"
    )


# --------------------------------------------------
# CLEAN PROFESSIONAL DANCER NAMES
# --------------------------------------------------

def clean_professional_names(
    partner_names: pd.Series
) -> pd.Series:
    """
    Clean professional dancer names from the DWTS dataset.

    This function:
    1. Removes temporary partner notes in parentheses.
    2. Keeps the primary professional dancer when a slash appears.
    3. Removes extra spaces around names.

    The original dataset column is not modified.
    """

    # Remove notes in parentheses.
    cleaned_names = partner_names.str.replace(
        r"\s*\(.*?\)", "", regex=True
    )

    # Keep the first name when multiple partners
    # are separated by a slash.
    cleaned_names = cleaned_names.str.split("/").str[0]

    # Remove unnecessary spaces.
    cleaned_names = cleaned_names.str.strip()

    return cleaned_names
