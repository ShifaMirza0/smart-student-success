
import streamlit as st

from database import (
    initialize_subjects,
    add_subject,
    get_subjects,
    delete_subject
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Subject Management",
    page_icon="📚",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F5F3E9 !important;
    color: #343B32 !important;
}

/* All headings */
h1, h2, h3, h4 {
    color: #465442 !important;
}

/* Normal text */
.stApp p,
.stApp label,
.stApp li,
.stMarkdown,
[data-testid="stMarkdownContainer"] p {
    color: #343B32 !important;
}

/* Widget labels */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
    color: #465442 !important;
    font-weight: 600 !important;
}

/* Text and number input boxes */
.stTextInput input,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #343B32 !important;
    -webkit-text-fill-color: #343B32 !important;
    border: 1px solid #A6AD98 !important;
    border-radius: 8px !important;
}

/* Number input controls */
.stNumberInput button {
    color: #465442 !important;
}

/* Form */
[data-testid="stForm"] {
    background-color: #E9E9DD !important;
    padding: 22px !important;
    border-radius: 12px !important;
    border: 1px solid #D5D8C8 !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #596B50 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* Button hover */
.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #3F503B !important;
    color: #FFFFFF !important;
}

/* Subject expanders */
[data-testid="stExpander"] {
    background-color: #E9E9DD !important;
    border: 1px solid #A6AD98 !important;
    border-radius: 10px !important;
}

/* Expander heading */
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary p {
    color: #465442 !important;
    font-weight: 600 !important;
}

/* Expander contents */
[data-testid="stExpander"] [data-testid="stMarkdownContainer"],
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
[data-testid="stExpander"] strong {
    color: #343B32 !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #E9E9DD !important;
    padding: 18px !important;
    border-radius: 10px !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #465442 !important;
}

/* Alerts */
[data-testid="stAlert"] p {
    color: #343B32 !important;
}

/* Footer */
.stCaption {
    color: #737968 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOGIN CHECK ----------------

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

initialize_subjects()

student_id = st.session_state.student_id


# ---------------- PAGE HEADING ----------------

st.title("📚 Subject Management")

st.write(
    "Organise your academic subjects and set study targets."
)

st.divider()


# ---------------- ADD SUBJECT ----------------

st.subheader("➕ Add New Subject")

with st.form("subject_form"):

    subject_name = st.text_input("Subject Name")

    subject_code = st.text_input("Subject Code")

    target_hours = st.number_input(
        "Target Study Hours",
        min_value=0.0,
        max_value=500.0,
        value=30.0,
        step=1.0
    )

    submit = st.form_submit_button(
        "Add Subject",
        use_container_width=True
    )

    if submit:

        if not subject_name.strip():
            st.error("Please enter a subject name.")

        else:

            success, message = add_subject(
                student_id,
                subject_name.strip(),
                subject_code.strip(),
                target_hours
            )

            if success:
                st.success(message)
                st.rerun()

            else:
                st.error(message)


st.divider()


# ---------------- DISPLAY SUBJECTS ----------------

st.subheader("📖 My Subjects")

subjects = get_subjects(student_id)

if subjects:

    st.metric("Total Subjects", len(subjects))

    for subject in subjects:

        subject_id = subject[0]
        name = subject[2]
        code = subject[3]
        hours = subject[4]

        with st.expander(f"📘 {name}"):

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Subject Code**")
                st.write(code if code else "Not provided")

            with col2:
                st.markdown("**Target Study Hours**")
                st.write(f"{hours} hours")

            st.divider()

            if st.button(
                "Delete Subject",
                key=f"delete_{subject_id}"
            ):

                delete_subject(subject_id, student_id)

                st.success("Subject deleted!")
                st.rerun()

else:

    st.info(
        "No subjects added yet. Add your first subject to get started!"
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Subject Management"
)
