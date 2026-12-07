import streamlit as st

from database.user_profile_db import save_profile
from modules.scheme_matching import match_user_profile


def _show_scheme_results(user_id):
    st.divider()
    st.header("Your SchemeMatch Results")
    st.write("We compared your saved profile with the schemes currently available in the catalogue.")
    st.caption(
        "These are preliminary screening results based on the information and conditions stored. "
        "They are not an official eligibility decision. Confirm details with the official scheme authority."
    )

    try:
        results = match_user_profile(user_id)
    except Exception as error:
        st.error(f"Your profile was saved, but scheme matching failed: {error}")
        st.info("Check that the schemes table contains records, then try again.")
        return

    if results.empty:
        st.warning("There are currently no schemes in the catalogue.")
        return

    counts = results["status"].value_counts()
    c1, c2, c3 = st.columns(3)
    c1.metric("Potentially eligible", int(counts.get("Potentially eligible", 0)))
    c2.metric("Needs verification", int(counts.get("Needs verification", 0)))
    c3.metric("Not eligible", int(counts.get("Not eligible", 0)))

    st.subheader("Schemes you may qualify for")
    potential = results[results["status"] == "Potentially eligible"]
    if potential.empty:
        st.info("No schemes currently pass all available sample conditions. Review the other results below.")
    else:
        for _, scheme in potential.iterrows():
            with st.container(border=True):
                st.subheader(str(scheme["scheme_name"]))
                st.success("Potentially eligible")
                if scheme.get("description"):
                    st.write(scheme["description"])
                for reason in scheme["passed_conditions"]:
                    st.write(f"✓ {reason}")
                amount = scheme.get("max_funding_amount")
                try:
                    if amount is not None and amount == amount:
                        st.write(f"Maximum funding shown: ₹{float(amount):,.0f}")
                except (TypeError, ValueError):
                    pass
                url = scheme.get("application_url") or scheme.get("source_url")
                if isinstance(url, str) and url.startswith(("https://", "http://")):
                    st.link_button("Open scheme information", url)

    with st.expander("Schemes needing verification"):
        pending = results[results["status"] == "Needs verification"]
        if pending.empty:
            st.write("No schemes in this category.")
        else:
            for _, scheme in pending.iterrows():
                st.markdown(f"**{scheme['scheme_name']}**")
                for reason in scheme["needs_verification"]:
                    st.write(f"• {reason}")
                st.divider()

    with st.expander("Schemes that did not match"):
        failed = results[results["status"] == "Not eligible"]
        if failed.empty:
            st.write("No schemes in this category.")
        else:
            for _, scheme in failed.iterrows():
                st.markdown(f"**{scheme['scheme_name']}**")
                for reason in scheme["failed_conditions"]:
                    st.write(f"• {reason}")
                st.divider()

    st.subheader("All scheme results")
    st.dataframe(
        results[["scheme_name", "status", "reason"]],
        use_container_width=True,
        hide_index=True
    )


def render_user_profile():
    st.title("Create Your SchemeMatch Profile")
    st.write("Enter your details so we can discover government schemes relevant to you.")
    st.info("Your information will be used to compare your profile with government scheme eligibility conditions.")

    with st.form("user_profile_form"):
        st.subheader("1. Personal Information")
        full_name = st.text_input("Full Name")
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=1, max_value=120, value=18)
        with col2:
            gender = st.selectbox("Gender (optional)", ["Prefer not to say", "Male", "Female", "Other"])

        state = st.selectbox("State / Union Territory", [
            "Select State / UT", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
            "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
            "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
            "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
            "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
            "Andaman and Nicobar Islands", "Chandigarh",
            "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh",
            "Lakshadweep", "Puducherry"
        ])
        district = st.text_input("District")
        location_type = st.selectbox("Location Type", ["Select", "Rural", "Urban"])

        st.divider()
        st.subheader("2. Education and Employment")
        education = st.selectbox("Highest Education Qualification", [
            "Select", "No formal education", "School", "12th Pass", "Diploma",
            "Undergraduate", "Graduate", "Postgraduate", "Doctorate", "Other"
        ])
        employment = st.selectbox("Employment Status", [
            "Select", "Student", "Employed", "Self-employed", "Unemployed",
            "Farmer", "Homemaker", "Other"
        ])
        occupation = st.text_input("Occupation (if applicable)")

        st.divider()
        st.subheader("3. Financial Information")
        annual_income = st.number_input("Annual Family Income (₹)", min_value=0, value=0, step=10000)
        st.caption("Enter approximate annual family income. Use 0 only if unknown; income-based schemes will need verification.")
        bpl_status = st.selectbox("BPL Status", ["Prefer not to say", "Yes", "No", "Unknown"])

        st.divider()
        st.subheader("4. Business and Agriculture")
        business_owner = st.radio("Do you own or operate a business?", ["No", "Yes"], horizontal=True)
        business_type, business_size, experience_years = "", "", 0
        if business_owner == "Yes":
            business_type = st.selectbox("Business Type", ["Manufacturing", "Retail", "Agriculture", "Technology", "Services", "Other"])
            business_size = st.selectbox("Business Size", ["Micro", "Small", "Medium", "Large"])
            experience_years = st.number_input("Business Experience (Years)", min_value=0, value=0)

        farmer = st.radio("Are you involved in agriculture?", ["No", "Yes"], horizontal=True)
        landholding = ""
        if farmer == "Yes":
            landholding = st.selectbox("Agricultural Landholding", [
                "No land", "Less than 1 hectare", "1 to 2 hectares", "More than 2 hectares", "Unknown"
            ])

        st.divider()
        st.subheader("5. Scheme Preferences")
        interests = st.multiselect("Which types of government support interest you?", [
            "Education and Scholarships", "Agriculture", "Business and Entrepreneurship", "Employment",
            "Housing", "Healthcare", "Women and Child Welfare", "Social Welfare",
            "Financial Assistance", "Skill Development", "Other"
        ])
        submitted = st.form_submit_button("Save Profile and Find Schemes", use_container_width=True)

    if submitted:
        if not full_name.strip():
            st.error("Please enter your full name.")
            return
        if state == "Select State / UT":
            st.error("Please select your state or UT.")
            return
        if not district.strip():
            st.error("Please enter your district.")
            return
        if location_type == "Select":
            st.error("Please select your location type.")
            return
        if education == "Select":
            st.error("Please select your education qualification.")
            return
        if employment == "Select":
            st.error("Please select your employment status.")
            return
        if not interests:
            st.error("Please select at least one scheme interest.")
            return

        profile = {
            "full_name": full_name.strip(), "age": int(age), "gender": gender,
            "state": state, "district": district.strip(), "location_type": location_type,
            "education": education, "employment": employment, "occupation": occupation.strip(),
            "annual_family_income": int(annual_income), "bpl_status": bpl_status,
            "business_owner": business_owner, "business_type": business_type,
            "business_size": business_size, "experience_years": int(experience_years),
            "farmer": farmer, "landholding": landholding, "interests": interests
        }
        try:
            user_id = save_profile(profile)
            st.session_state["current_user_id"] = user_id
            st.success("Your profile has been saved successfully!")
            st.write("Your User ID:")
            st.code(user_id)
            _show_scheme_results(user_id)
        except Exception as error:
            st.error(f"Unable to save your profile: {error}")
    elif st.session_state.get("current_user_id"):
        st.info("Your previously saved profile is available below.")
        _show_scheme_results(st.session_state["current_user_id"])
