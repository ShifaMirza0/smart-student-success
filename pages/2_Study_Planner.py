
import streamlit as st
from datetime import date

from database import (
    initialize_subjects,
    initialize_tasks,
    get_subjects,
    add_task,
    get_tasks,
    complete_task,
    delete_task
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Study Planner",
    page_icon="📅",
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

/* Headings */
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
[data-testid="stWidgetLabel"] p {
    color: #465442 !important;
    font-weight: 600 !important;
}

/* Text input */
.stTextInput input,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #343B32 !important;
    -webkit-text-fill-color: #343B32 !important;
    border: 1px solid #A6AD98 !important;
    border-radius: 8px !important;
}

/* Date input */
.stDateInput input {
    background-color: #FFFFFF !important;
    color: #343B32 !important;
    -webkit-text-fill-color: #343B32 !important;
}

/* Select box */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #343B32 !important;
    border-color: #A6AD98 !important;
}

/* Select box text */
[data-baseweb="select"] span {
    color: #343B32 !important;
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

/* Task cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #E9E9DD !important;
    border: 1px solid #D5D8C8 !important;
    border-radius: 12px !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #E9E9DD !important;
    padding: 18px !important;
    border-radius: 10px !important;
    border: 1px solid #D5D8C8 !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #465442 !important;
}

/* Alerts */
[data-testid="stAlert"] p {
    color: #343B32 !important;
}

/* Captions */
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
initialize_tasks()

student_id = st.session_state.student_id


# ---------------- PAGE HEADING ----------------

st.title("📅 Study Planner")

st.write(
    "Plan your studies, manage deadlines and achieve your academic goals."
)

st.divider()


# ---------------- FETCH SUBJECTS ----------------

subjects = get_subjects(student_id)

if not subjects:

    st.warning(
        "Please add subjects before creating study tasks."
    )

else:

    subject_options = {
        subject[2]: subject[0]
        for subject in subjects
    }

    st.subheader("➕ Create New Study Task")

    with st.form("task_form"):

        task_name = st.text_input("Task Name")

        subject_name = st.selectbox(
            "Select Subject",
            list(subject_options.keys())
        )

        deadline = st.date_input(
            "Deadline",
            min_value=date.today()
        )

        study_hours = st.number_input(
            "Planned Study Hours",
            min_value=0.5,
            max_value=24.0,
            value=2.0,
            step=0.5
        )

        submit = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if submit:

            if not task_name.strip():

                st.error("Please enter a task name.")

            else:

                success = add_task(
                    student_id,
                    subject_options[subject_name],
                    task_name.strip(),
                    deadline.isoformat(),
                    study_hours
                )

                if success:
                    st.success("Study task added successfully!")
                    st.rerun()

                else:
                    st.error("Unable to add task.")


st.divider()


# ---------------- DISPLAY TASKS ----------------

st.subheader("📋 My Study Tasks")

tasks = get_tasks(student_id)

if tasks:

    pending = [
        task for task in tasks
        if task[5] == "Pending"
    ]

    completed = [
        task for task in tasks
        if task[5] == "Completed"
    ]

    # Statistics

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", len(tasks))
    col2.metric("Pending Tasks", len(pending))
    col3.metric("Completed Tasks", len(completed))

    st.divider()

    # Pending tasks

    st.subheader("⏳ Pending Tasks")

    if pending:

        for task in pending:

            task_id, name, subject, deadline, hours, status = task

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(f"### {name}")

                    st.write(f"**Subject:** {subject}")

                    st.write(f"📅 **Deadline:** {deadline}")

                    st.write(f"⏱️ **Planned Study Hours:** {hours}")

                    if deadline < date.today().isoformat():
                        st.error("Overdue task!")

                with col2:

                    if st.button(
                        "Mark Complete",
                        key=f"complete_{task_id}",
                        use_container_width=True
                    ):

                        complete_task(task_id, student_id)
                        st.rerun()

                    if st.button(
                        "Delete",
                        key=f"delete_{task_id}",
                        use_container_width=True
                    ):

                        delete_task(task_id, student_id)
                        st.rerun()

    else:

        st.success("Excellent! You have no pending tasks.")

    st.divider()

    # Completed tasks

    st.subheader("✅ Completed Tasks")

    if completed:

        for task in completed:

            st.success(
                f"{task[1]} — {task[2]}"
            )

    else:

        st.info("No completed tasks yet.")

else:

    st.info(
        "You haven't created any study tasks yet. "
        "Add your first task above!"
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Study Planner"
)
