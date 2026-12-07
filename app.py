
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.registration import register_beneficiary
from modules.scheme_matching import match_schemes
from modules.user_profile import render_user_profile


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

DATABASE_PATH = PROJECT_DIR / "database" / "schemematch.db"
CLUSTERED_DATA_PATH = PROJECT_DIR / "data" / "clustered_beneficiaries.csv"

st.set_page_config(
    page_title="SchemeMatch",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# SIMPLE PROFESSIONAL DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.main {
    background-color: #F7F9FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E5EAF2;
}

[data-testid="stSidebar"] h1 {
    color: #174A8B;
}

h1, h2, h3 {
    color: #183B66;
}

p, label {
    color: #34445A;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E5EAF2;
    padding: 20px;
    border-radius: 12px;
}

div.stButton > button {
    background-color: #2166B1;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 18px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #174A8B;
    color: white;
}

div[data-testid="stFormSubmitButton"] button {
    background-color: #2166B1;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def load_beneficiaries():
    with get_connection() as connection:
        return pd.read_sql_query(
            "SELECT * FROM beneficiaries ORDER BY beneficiary_id",
            connection
        )


def load_schemes():
    with get_connection() as connection:
        return pd.read_sql_query(
            "SELECT * FROM schemes",
            connection
        )


def go_to_page(page_name):
    """Update sidebar navigation before Streamlit reruns the app."""
    st.session_state["navigation"] = page_name


# --------------------------------------------------
# DATABASE CHECK
# --------------------------------------------------

if not DATABASE_PATH.exists():
    st.error("Database not found. Please run python database/db.py first.")
    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.title("🎯 SchemeMatch")

    st.caption("Beneficiary & Scheme Assistance")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Home",
            "Create My Profile",
            "Register Beneficiary",
            "Find Schemes",
            "Beneficiary Records",
            "Cluster Analysis"
        ],
        key="navigation"
    )

    st.divider()

    st.caption("Simple. Smart. Accessible.")
    st.caption("SchemeMatch | AI/ML Project")


# Load latest data on every page interaction
beneficiaries = load_beneficiaries()
schemes = load_schemes()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if page == "Home":

    st.title("Welcome to SchemeMatch 👋")

    st.write(
        "A simple platform to organize beneficiaries, "
        "discover potentially matching schemes and explore "
        "groups created using machine learning."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Beneficiaries",
            len(beneficiaries)
        )

    with col2:
        st.metric(
            "Available Schemes",
            len(schemes)
        )

    with col3:
        state_count = (
            beneficiaries["state"].nunique()
            if not beneficiaries.empty else 0
        )

        st.metric(
            "States Covered",
            state_count
        )

    st.divider()

    st.subheader("What would you like to do?")

    col1, col2 = st.columns(2)

    with col1:
        st.info("### 📝 Register a Beneficiary")
        st.write("Add a new beneficiary to the database.")

        st.button(
            "Go to Registration",
            use_container_width=True,
            on_click=go_to_page,
            args=("Register Beneficiary",)
        )

    with col2:
        st.info("### 🔍 Find Suitable Schemes")
        st.write("Check which sample schemes match a beneficiary.")

        st.button(
            "Find Schemes",
            use_container_width=True,
            on_click=go_to_page,
            args=("Find Schemes",)
        )

    st.divider()

    st.subheader("Business Type Overview")

    if not beneficiaries.empty:

        business_counts = (
            beneficiaries["business_type"]
            .value_counts()
            .rename_axis("Business Type")
            .reset_index(name="Beneficiaries")
        )

        st.bar_chart(
            business_counts,
            x="Business Type",
            y="Beneficiaries"
        )

    else:
        st.info("No beneficiary records available yet.")


# --------------------------------------------------
# GENERAL USER PROFILE
# --------------------------------------------------

elif page == "Create My Profile":

    render_user_profile()


# --------------------------------------------------
# BENEFICIARY REGISTRATION
# --------------------------------------------------

elif page == "Register Beneficiary":

    st.title("📝 Beneficiary Registration")

    st.write(
        "Enter the details below to register a new beneficiary."
    )

    st.caption("Fields marked with * are required.")

    with st.form("beneficiary_registration"):

        st.subheader("Personal and Business Information")

        col1, col2 = st.columns(2)

        with col1:

            beneficiary_id = st.text_input(
                "Beneficiary ID *",
                placeholder="Example: B011"
            )

            age = st.number_input(
                "Age *",
                min_value=1,
                max_value=120,
                value=25
            )

            annual_income = st.number_input(
                "Annual Income (₹) *",
                min_value=0,
                value=150000
            )

            state = st.text_input(
                "State *",
                placeholder="Example: Punjab"
            )

            business_type = st.selectbox(
                "Business Type",
                [
                    "Manufacturing",
                    "Retail",
                    "Agriculture",
                    "Technology",
                    "Services"
                ]
            )

        with col2:

            experience_years = st.number_input(
                "Business Experience (Years)",
                min_value=0.0,
                value=2.0,
                step=0.5
            )

            business_size = st.selectbox(
                "Business Size",
                ["Small", "Medium", "Large"]
            )

            funding_required = st.number_input(
                "Funding Required (₹)",
                min_value=0,
                value=200000
            )

            location_type = st.selectbox(
                "Location Type",
                ["Rural", "Urban"]
            )

        submitted = st.form_submit_button(
            "Register Beneficiary",
            use_container_width=True
        )

    if submitted:

        if not beneficiary_id.strip() or not state.strip():

            st.error("Please enter both Beneficiary ID and State.")

        elif beneficiary_id.strip() in (
            beneficiaries["beneficiary_id"].astype(str).values
        ):

            st.error(
                "This Beneficiary ID already exists. "
                "Please use another ID."
            )

        else:

            data = {
                "beneficiary_id": beneficiary_id.strip(),
                "age": age,
                "annual_income": annual_income,
                "state": state.strip(),
                "business_type": business_type,
                "experience_years": experience_years,
                "business_size": business_size,
                "funding_required": funding_required,
                "location_type": location_type
            }

            try:
                register_beneficiary(data)

                st.session_state["registration_success"] = (
                    beneficiary_id.strip()
                )

                st.rerun()

            except (ValueError, FileNotFoundError) as error:
                st.error(str(error))

    if "registration_success" in st.session_state:

        st.success(
            "Beneficiary "
            + st.session_state["registration_success"]
            + " registered successfully!"
        )

        if st.button("Dismiss message"):
            del st.session_state["registration_success"]
            st.rerun()


# --------------------------------------------------
# SCHEME MATCHING
# --------------------------------------------------

elif page == "Find Schemes":

    st.title("🔍 Find Suitable Schemes")

    st.write(
        "Select a beneficiary to check which sample schemes "
        "they potentially match."
    )

    if beneficiaries.empty:

        st.warning("No beneficiaries found. Please register first.")

    else:

        beneficiary_ids = beneficiaries[
            "beneficiary_id"
        ].astype(str).tolist()

        selected_id = st.selectbox(
            "Choose Beneficiary ID",
            beneficiary_ids
        )

        selected_beneficiary = beneficiaries[
            beneficiaries["beneficiary_id"] == selected_id
        ].iloc[0]

        st.info(
            f"Selected beneficiary: {selected_id} | "
            f"Business: {selected_beneficiary['business_type']} | "
            f"State: {selected_beneficiary['state']}"
        )

        if st.button("Check Matching Schemes", use_container_width=True):

            try:

                results = match_schemes(selected_id)

                matching = results[
                    results["potential_match"] == True
                ]

                st.divider()

                st.subheader("Matching Results")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Potential Matches",
                        len(matching)
                    )

                with col2:
                    st.metric(
                        "Schemes Checked",
                        len(results)
                    )

                if matching.empty:

                    st.warning(
                        "No sample schemes matched this beneficiary."
                    )

                else:

                    st.success(
                        f"{len(matching)} potential scheme match(es) found."
                    )

                    for _, scheme in matching.iterrows():

                        with st.container(border=True):

                            st.subheader(scheme["scheme_name"])

                            st.write(
                                "Scheme ID: "
                                + str(scheme["scheme_id"])
                            )

                            st.write(
                                "Maximum funding amount: ₹"
                                + f"{scheme['max_funding_amount']:,.0f}"
                            )

                            st.success("Implemented sample conditions passed.")

                with st.expander("View detailed matching results"):

                    st.dataframe(
                        results,
                        use_container_width=True,
                        hide_index=True
                    )

                st.caption(
                    "These are potential matches based only on the "
                    "conditions implemented in the sample dataset. "
                    "They are not official eligibility or approval decisions."
                )

            except ValueError as error:
                st.error(str(error))


# --------------------------------------------------
# BENEFICIARY RECORDS
# --------------------------------------------------

elif page == "Beneficiary Records":

    st.title("📋 Beneficiary Records")

    st.write("View and search all registered beneficiaries.")

    if beneficiaries.empty:

        st.info("No beneficiary records found.")

    else:

        st.metric(
            "Total Registered Beneficiaries",
            len(beneficiaries)
        )

        search = st.text_input(
            "Search by Beneficiary ID",
            placeholder="Enter an ID, for example B001"
        )

        filtered = beneficiaries

        if search.strip():

            filtered = beneficiaries[
                beneficiaries["beneficiary_id"]
                .astype(str)
                .str.contains(search.strip(), case=False)
            ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Showing {len(filtered)} of {len(beneficiaries)} records."
        )


# --------------------------------------------------
# CLUSTER ANALYSIS
# --------------------------------------------------

elif page == "Cluster Analysis":

    st.title("📊 Beneficiary Cluster Analysis")

    st.write(
        "Explore beneficiary groups generated by the K-Means "
        "clustering algorithm."
    )

    if not CLUSTERED_DATA_PATH.exists():

        st.warning(
            "Clustering results are not available yet."
        )

        st.code("python models/clustering.py")

    else:

        clustered = pd.read_csv(CLUSTERED_DATA_PATH)

        if "cluster" not in clustered.columns:

            st.error("Cluster column is missing from the results.")

        elif clustered.empty:

            st.info("No clustering records available.")

        else:

            cluster_count = clustered["cluster"].nunique()

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Number of Clusters",
                    cluster_count
                )

            with col2:
                st.metric(
                    "Clustered Beneficiaries",
                    len(clustered)
                )

            st.divider()

            st.subheader("Cluster Distribution")

            counts = (
                clustered["cluster"]
                .value_counts()
                .sort_index()
                .rename_axis("Cluster")
                .reset_index(name="Beneficiaries")
            )

            st.bar_chart(
                counts,
                x="Cluster",
                y="Beneficiaries"
            )

            st.subheader("Clustered Records")

            st.dataframe(
                clustered,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Clusters represent groups of similar profiles. "
                "They do not determine scheme eligibility."
            )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "SchemeMatch | Beneficiary Clustering and Scheme Matching"
)

st.caption(
    "Built with Python, SQLite, Scikit-learn and Streamlit."
)
