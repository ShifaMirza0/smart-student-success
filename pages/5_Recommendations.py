
import streamlit as st
import pandas as pd

from database import (
    initialize_subjects,
    initialize_tasks,
    initialize_quiz,
    get_subjects,
    get_quiz_history,
    get_tasks
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Recommendations",
    page_icon="💡",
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

[data-testid="stMetric"] {
    background-color: #E9E9DD;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #D5D8C8;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #465442 !important;
}

.recommendation-card {
    background-color: #E9E9DD;
    padding: 18px;
    border-radius: 12px;
    border-left: 5px solid #596B50;
    margin-bottom: 15px;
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
quiz_history = get_quiz_history(student_id)
tasks = get_tasks(student_id)


# ---------------- PAGE HEADING ----------------

st.title("💡 Smart Study Recommendations")

st.write(
    "Personalized suggestions to help you improve "
    "your academic performance and study habits."
)

st.divider()


# ---------------- PERFORMANCE SUMMARY ----------------

st.subheader("Your Performance Summary")

overall_average = (
    sum(quiz[4] for quiz in quiz_history) / len(quiz_history)
    if quiz_history else 0
)

total_tasks = len(tasks)

completed_tasks = sum(
    1 for task in tasks if task[5] == "Completed"
)

pending_tasks = total_tasks - completed_tasks

completion_percentage = (
    completed_tasks / total_tasks * 100
    if total_tasks else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Overall Quiz Average",
    f"{overall_average:.1f}%"
)

col2.metric(
    "Total Quiz Attempts",
    len(quiz_history)
)

col3.metric(
    "Completed Tasks",
    completed_tasks
)

col4.metric(
    "Pending Tasks",
    pending_tasks
)

st.progress(completion_percentage / 100)

st.caption(
    f"Task completion rate: {completion_percentage:.1f}%"
)

st.divider()


# ---------------- SUBJECT-WISE RECOMMENDATIONS ----------------

st.subheader("Subject-wise Recommendations")

if subjects:

    for subject in subjects:

        subject_id = subject[0]
        subject_name = subject[2]

        # Filter quiz attempts for this subject
        subject_quizzes = [
            quiz for quiz in quiz_history
            if quiz[1] == subject_name
        ]

        with st.container(border=True):

            st.markdown(
                f"### 📚 {subject_name}"
            )

            if subject_quizzes:

                average = sum(
                    quiz[4] for quiz in subject_quizzes
                ) / len(subject_quizzes)

                st.progress(
                    min(max(average / 100, 0.0), 1.0)
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Average Score",
                    f"{average:.1f}%"
                )

                col2.metric(
                    "Quiz Attempts",
                    len(subject_quizzes)
                )

                if average < 40:

                    st.warning(
                        "Needs Improvement: Focus on basic concepts, "
                        "read your notes carefully and practise "
                        "more questions."
                    )

                elif average < 70:

                    st.info(
                        "Moderate Performance: Revise difficult "
                        "topics and attempt additional quizzes "
                        "to improve your understanding."
                    )

                else:

                    st.success(
                        "Good Performance: You are doing well! "
                        "Continue revising and practising to "
                        "maintain your performance."
                    )

            else:

                st.info(
                    "No quiz attempts yet. Take a quiz in this "
                    "subject to receive performance-based suggestions."
                )

else:

    st.info(
        "Add subjects to receive personalized recommendations."
    )


st.divider()


# ---------------- STUDY PLANNER SUGGESTIONS ----------------

st.subheader("📅 Study Planner Suggestions")

if pending_tasks > 0:

    st.markdown("""
    <div class="recommendation-card">
        <h4>📌 Pending Tasks</h4>
        You have pending study tasks. Prioritize tasks with
        the nearest deadlines and complete them one by one.
    </div>
    """, unsafe_allow_html=True)

elif total_tasks > 0:

    st.success(
        "Excellent! You have completed all your planned tasks."
    )

else:

    st.info(
        "Create study tasks to receive study planner suggestions."
    )


# ---------------- OVERDUE TASK DETECTION ----------------

if tasks:

    today = pd.Timestamp.today().date()

    overdue_tasks = []

    for task in tasks:

        if task[5] == "Pending":

            try:
                deadline = pd.to_datetime(
                    task[3]
                ).date()

                if deadline < today:
                    overdue_tasks.append(task)

            except (ValueError, TypeError):
                continue

    if overdue_tasks:

        st.warning(
            f"You have {len(overdue_tasks)} overdue task(s). "
            "Try completing these tasks as soon as possible."
        )

        for task in overdue_tasks:

            st.markdown(
                f"""
                <div class="recommendation-card">
                    <b>{task[1]}</b><br>
                    Subject: {task[2]}<br>
                    Deadline: {task[3]}
                </div>
                """,
                unsafe_allow_html=True
            )

    else:

        st.success("You have no overdue pending tasks!")


st.divider()


# ---------------- GENERAL STUDY TIPS ----------------

st.subheader("📖 General Study Tips")

tips = [
    "Create a realistic daily study timetable.",
    "Study difficult subjects when you feel most focused.",
    "Take short breaks between study sessions.",
    "Practise MCQs regularly to test your understanding.",
    "Revise previously studied topics every week.",
    "Track your progress and work on weaker subjects.",
    "Complete assignments before their deadlines.",
    "Set small and achievable daily learning goals."
]

for index, tip in enumerate(tips, start=1):

    st.markdown(
        f"""
        <div class="recommendation-card">
            <b>{index}.</b> {tip}
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Small improvements every day lead to better results."
)
