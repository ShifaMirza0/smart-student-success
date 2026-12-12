
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    initialize_subjects,
    initialize_tasks,
    initialize_quiz,
    get_subjects,
    get_tasks,
    get_quiz_history
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Performance Analytics",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM STYLING ----------------

st.markdown("""
<style>

.stApp {
    background-color: #F5F3E9;
    color: #343B32;
}

h1, h2, h3, h4 {
    color: #465442 !important;
}

.stApp p,
[data-testid="stMarkdownContainer"] p {
    color: #343B32 !important;
}

[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p {
    color: #465442 !important;
}

[data-testid="stMetric"] {
    background-color: #E9E9DD;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #D5D8C8;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #465442 !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #E9E9DD;
    border: 1px solid #D5D8C8;
    border-radius: 12px;
}

.stAlert p {
    color: #343B32 !important;
}

hr {
    border-color: #D5D8C8;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOGIN CHECK ----------------

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

student_id = st.session_state["student_id"]


# ---------------- INITIALIZE DATABASE ----------------

initialize_subjects()
initialize_tasks()
initialize_quiz()


# ---------------- RETRIEVE DATA ----------------

subjects = get_subjects(student_id)
tasks = get_tasks(student_id)
quiz_history = get_quiz_history(student_id)


# ---------------- PAGE HEADING ----------------

st.title("📊 Academic Performance Analytics")

st.write(
    "Understand your academic progress through "
    "visual insights and performance statistics."
)

st.divider()


# ---------------- CALCULATE STATISTICS ----------------

total_subjects = len(subjects)
total_tasks = len(tasks)

completed_tasks = sum(
    1 for task in tasks if task[5] == "Completed"
)

pending_tasks = total_tasks - completed_tasks

average_score = (
    sum(quiz[4] for quiz in quiz_history) / len(quiz_history)
    if quiz_history else 0
)

total_study_hours = sum(
    task[4] for task in tasks
)

completion_percentage = (
    (completed_tasks / total_tasks) * 100
    if total_tasks else 0
)


# ---------------- ACADEMIC OVERVIEW ----------------

st.subheader("Your Academic Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Subjects",
    total_subjects
)

col2.metric(
    "Total Tasks",
    total_tasks
)

col3.metric(
    "Completed Tasks",
    completed_tasks
)

col4.metric(
    "Average Quiz Score",
    f"{average_score:.1f}%"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Pending Tasks",
    pending_tasks
)

col2.metric(
    "Task Completion",
    f"{completion_percentage:.1f}%"
)

col3.metric(
    "Planned Study Hours",
    f"{total_study_hours:.1f} hrs"
)

st.divider()


# ---------------- TASK COMPLETION ANALYSIS ----------------

st.subheader("Task Completion Analysis")

if tasks:

    task_data = pd.DataFrame({
        "Status": ["Completed", "Pending"],
        "Number of Tasks": [
            completed_tasks,
            pending_tasks
        ]
    })

    fig = px.pie(
        task_data,
        names="Status",
        values="Number of Tasks",
        hole=0.5,
        title="Completed vs Pending Tasks",
        color="Status",
        color_discrete_map={
            "Completed": "#596B50",
            "Pending": "#C6B98B"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        paper_bgcolor="#F5F3E9",
        plot_bgcolor="#F5F3E9",
        font_color="#343B32",
        title_font_color="#465442",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info("Add study tasks to view task completion analysis.")


st.divider()


# ---------------- SUBJECT-WISE PERFORMANCE ----------------

st.subheader("Subject-wise Performance")

if quiz_history:

    quiz_data = pd.DataFrame(
        quiz_history,
        columns=[
            "ID",
            "Subject",
            "Score",
            "Total Questions",
            "Percentage",
            "Attempted At"
        ]
    )

    subject_performance = (
        quiz_data.groupby("Subject")["Percentage"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        subject_performance,
        x="Subject",
        y="Percentage",
        text_auto=".1f",
        title="Average Quiz Score by Subject",
        color_discrete_sequence=["#596B50"]
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        paper_bgcolor="#F5F3E9",
        plot_bgcolor="#F5F3E9",
        font_color="#343B32",
        title_font_color="#465442",
        yaxis_title="Average Score (%)",
        xaxis_title="Subject",
        yaxis_range=[0, 110]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info("Attempt quizzes to view subject-wise performance.")


st.divider()


# ---------------- QUIZ PROGRESS ----------------

st.subheader("Quiz Performance Progress")

if quiz_history:

    progress_data = quiz_data.copy()

    progress_data["Attempted At"] = pd.to_datetime(
        progress_data["Attempted At"],
        errors="coerce"
    )

    progress_data = progress_data.dropna(
        subset=["Attempted At"]
    ).sort_values("Attempted At")

    if not progress_data.empty:

        fig = px.line(
            progress_data,
            x="Attempted At",
            y="Percentage",
            markers=True,
            title="Your Quiz Score Progress",
            color_discrete_sequence=["#596B50"]
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=9)
        )

        fig.update_layout(
            paper_bgcolor="#F5F3E9",
            plot_bgcolor="#F5F3E9",
            font_color="#343B32",
            title_font_color="#465442",
            yaxis_title="Score (%)",
            xaxis_title="Quiz Date",
            yaxis_range=[0, 110]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("Quiz date information is not available.")

else:

    st.info("Complete quizzes to track your progress.")


st.divider()


# ---------------- STUDY HOURS ANALYSIS ----------------

st.subheader("Planned Study Hours by Subject")

if tasks:

    task_data = pd.DataFrame(
        tasks,
        columns=[
            "ID",
            "Task",
            "Subject",
            "Deadline",
            "Study Hours",
            "Status"
        ]
    )

    study_hours = (
        task_data.groupby("Subject")["Study Hours"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        study_hours,
        x="Subject",
        y="Study Hours",
        text_auto=".1f",
        title="Total Planned Study Hours",
        color_discrete_sequence=["#8A9274"]
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        paper_bgcolor="#F5F3E9",
        plot_bgcolor="#F5F3E9",
        font_color="#343B32",
        title_font_color="#465442",
        yaxis_title="Study Hours",
        xaxis_title="Subject"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info("Add study tasks to view planned study hours.")


st.divider()


# ---------------- QUIZ HISTORY ----------------

st.subheader("Quiz History")

if quiz_history:

    display_data = quiz_data[
        [
            "Subject",
            "Score",
            "Total Questions",
            "Percentage",
            "Attempted At"
        ]
    ].copy()

    display_data["Percentage"] = (
        display_data["Percentage"].round(2)
    )

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No quiz attempts recorded yet.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Academic Performance Analytics"
)
