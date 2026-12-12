import streamlit as st

from database import (
    initialize_subjects,
    initialize_quiz,
    get_subjects,
    save_quiz_result,
    get_quiz_history
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Quiz System",
    page_icon="📝",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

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
.stApp label,
.stMarkdown,
[data-testid="stMarkdownContainer"] p {
    color: #343B32 !important;
}

[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p {
    color: #465442 !important;
    font-weight: 600 !important;
}

[data-baseweb="select"] > div {
    background-color: white !important;
    color: #343B32 !important;
}

[data-baseweb="select"] span {
    color: #343B32 !important;
}

[data-testid="stForm"] {
    background-color: #E9E9DD !important;
    padding: 22px !important;
    border-radius: 12px !important;
    border: 1px solid #D5D8C8 !important;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #596B50 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #3F503B !important;
    color: white !important;
}

[data-testid="stMetric"] {
    background-color: #E9E9DD !important;
    padding: 18px !important;
    border-radius: 10px !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #465442 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOGIN CHECK ----------------

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

initialize_subjects()
initialize_quiz()

student_id = st.session_state.student_id


# ---------------- QUESTION BANK ----------------

quiz_questions = {

    "data structures": [

        {
            "question": "Which data structure follows LIFO?",
            "options": [
                "Queue",
                "Stack",
                "Linked List",
                "Tree"
            ],
            "answer": "Stack"
        },

        {
            "question": "Which data structure follows FIFO?",
            "options": [
                "Stack",
                "Tree",
                "Queue",
                "Graph"
            ],
            "answer": "Queue"
        },

        {
            "question": "Which operation inserts an element into a stack?",
            "options": [
                "Pop",
                "Push",
                "Delete",
                "Remove"
            ],
            "answer": "Push"
        },

        {
            "question": "Which data structure is used in recursion?",
            "options": [
                "Queue",
                "Stack",
                "Array",
                "Graph"
            ],
            "answer": "Stack"
        },

        {
            "question": "Which data structure stores elements in connected nodes?",
            "options": [
                "Array",
                "Linked List",
                "Stack",
                "Queue"
            ],
            "answer": "Linked List"
        }
    ],

    "java": [

        {
            "question": "Which keyword is used to create a class in Java?",
            "options": [
                "define",
                "class",
                "create",
                "object"
            ],
            "answer": "class"
        },

        {
            "question": "Which method is the starting point of a Java program?",
            "options": [
                "start()",
                "run()",
                "main()",
                "execute()"
            ],
            "answer": "main()"
        },

        {
            "question": "Which keyword is used for inheritance in Java?",
            "options": [
                "implements",
                "extends",
                "inherits",
                "super"
            ],
            "answer": "extends"
        },

        {
            "question": "Which of these is not a primitive data type in Java?",
            "options": [
                "int",
                "char",
                "boolean",
                "String"
            ],
            "answer": "String"
        },

        {
            "question": "Which keyword is used to create an object in Java?",
            "options": [
                "class",
                "new",
                "this",
                "static"
            ],
            "answer": "new"
        }
    ],

    "operating systems": [

        {
            "question": "What is the core component of an operating system?",
            "options": [
                "Compiler",
                "Kernel",
                "Browser",
                "Editor"
            ],
            "answer": "Kernel"
        },

        {
            "question": "Which scheduling algorithm gives each process a fixed time slice?",
            "options": [
                "FCFS",
                "SJF",
                "Round Robin",
                "Priority"
            ],
            "answer": "Round Robin"
        },

        {
            "question": "What does PCB stand for?",
            "options": [
                "Process Control Block",
                "Program Code Block",
                "Process Computer Base",
                "Program Control Base"
            ],
            "answer": "Process Control Block"
        },

        {
            "question": "Which of these is responsible for managing memory?",
            "options": [
                "Operating System",
                "Text Editor",
                "Web Browser",
                "Compiler"
            ],
            "answer": "Operating System"
        },

        {
            "question": "Which state indicates that a process is waiting for CPU execution?",
            "options": [
                "Running",
                "Ready",
                "Terminated",
                "New"
            ],
            "answer": "Ready"
        }
    ]
}


# ---------------- PAGE HEADING ----------------

st.title("📝 Academic Quiz System")

st.write(
    "Test your knowledge, improve your understanding "
    "and track your academic performance."
)

st.divider()


# ---------------- FETCH SUBJECTS ----------------

subjects = get_subjects(student_id)

if not subjects:

    st.warning(
        "No subjects available. Please add subjects "
        "in the Subjects section first."
    )

    st.stop()


subject_options = {
    subject[2]: subject[0]
    for subject in subjects
}


# ---------------- SUBJECT SELECTION ----------------

st.subheader("📚 Select Your Subject")

selected_subject = st.selectbox(
    "Choose a subject for the quiz",
    list(subject_options.keys())
)

subject_key = selected_subject.strip().lower()

if subject_key not in quiz_questions:

    st.warning(
        f"No questions are currently available for "
        f"{selected_subject}. Please select Data Structures, "
        "Java or Operating Systems."
    )

    st.info(
        "More subject-wise questions can be added to the "
        "question bank."
    )

    st.stop()


questions = quiz_questions[subject_key]

st.success(
    f"{len(questions)} questions available for {selected_subject}"
)

st.divider()


# ---------------- QUIZ QUESTIONS ----------------

st.subheader("✍️ Answer the Questions")

with st.form("quiz_form"):

    user_answers = []

    for index, question in enumerate(questions):

        st.markdown(
            f"### Question {index + 1}"
        )

        st.write(question["question"])

        selected_answer = st.radio(
            "Choose your answer:",
            question["options"],
            key=f"question_{subject_key}_{index}",
            index=None
        )

        user_answers.append(selected_answer)

        st.divider()

    submit_quiz = st.form_submit_button(
        "Submit Quiz",
        use_container_width=True
    )


# ---------------- CALCULATE RESULT ----------------

if submit_quiz:

    if any(answer is None for answer in user_answers):

        st.error("Please answer all questions before submitting.")

    else:

        score = 0

        for index, question in enumerate(questions):

            if user_answers[index] == question["answer"]:
                score += 1

        total_questions = len(questions)

        percentage = (score / total_questions) * 100

        save_quiz_result(
            student_id,
            subject_options[selected_subject],
            score,
            total_questions
        )

        st.session_state.quiz_result = {
            "subject": selected_subject,
            "score": score,
            "total": total_questions,
            "percentage": percentage,
            "answers": user_answers,
            "questions": questions.copy()
        }

        st.rerun()


# ---------------- DISPLAY RESULT ----------------

if "quiz_result" in st.session_state:

    result = st.session_state.quiz_result

    if result["subject"] == selected_subject:

        st.divider()

        st.header("🏆 Your Quiz Result")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Score",
            f'{result["score"]}/{result["total"]}'
        )

        col2.metric(
            "Percentage",
            f'{result["percentage"]:.1f}%'
        )

        col3.metric(
            "Correct Answers",
            result["score"]
        )

        st.progress(
            result["percentage"] / 100
        )

        if result["percentage"] >= 80:
            st.success("Excellent work! Keep it up.")

        elif result["percentage"] >= 50:
            st.info("Good effort! Keep practising.")

        else:
            st.warning("You need more practice. Don't give up!")

        st.subheader("📖 Answer Review")

        for index, question in enumerate(result["questions"]):

            st.markdown(
                f"**Question {index + 1}: "
                f"{question['question']}**"
            )

            st.write(
                f"Your answer: {result['answers'][index]}"
            )

            st.write(
                f"Correct answer: {question['answer']}"
            )

            if result["answers"][index] == question["answer"]:
                st.success("Correct answer!")

            else:
                st.error("Incorrect answer.")

            st.divider()


# ---------------- QUIZ HISTORY ----------------

st.subheader("📊 Quiz History")

history = get_quiz_history(student_id)

if history:

    subject_history = [
        attempt for attempt in history
        if attempt[1] == selected_subject
    ]

    if subject_history:

        for attempt in subject_history:

            st.markdown(
                f"""
                **Subject:** {attempt[1]}

                **Score:** {attempt[2]}/{attempt[3]}

                **Percentage:** {attempt[4]:.1f}%

                **Attempted At:** {attempt[5]}
                """
            )

            st.divider()

    else:

        st.info("You have not attempted a quiz for this subject yet.")

else:

    st.info("Your quiz attempts will appear here.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Academic Quiz System"
)