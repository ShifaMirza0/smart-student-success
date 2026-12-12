import streamlit as st
import random

from database import (
    initialize_database,
    register_student,
    login_student
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Student Success",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()

# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_name" not in st.session_state:
    st.session_state.student_name = ""

if "student_id" not in st.session_state:
    st.session_state.student_id = None

# ---------------- MOTIVATIONAL QUOTES ----------------

quotes = [
    "Success is the sum of small efforts repeated every day.",
    "Your future is created by what you do today.",
    "Small progress is still progress.",
    "Believe in yourself and keep moving forward.",
    "Learning never exhausts the mind.",
    "Dream big, work hard, stay focused.",
    "Every expert was once a beginner."
]

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F5F3E9;
    color: #343B32;
}

/* Headings */
h1, h2, h3, h4, h5 {
    color: #465442 !important;
}

/* Normal text */
p, label, span, li {
    color: #343B32;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #343B32 !important;
    -webkit-text-fill-color: #343B32 !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #596B50 !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E6E7D8;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #E9E9DD;
    padding: 18px;
    border-radius: 12px;
}

/* Forms */
div[data-testid="stForm"] {
    background-color: #E9E9DD;
    padding: 25px;
    border-radius: 12px;
}

/* Quote */
.quote-box {
    background-color: #E6E7D8;
    color: #465442 !important;
    padding: 18px;
    border-left: 5px solid #596B50;
    border-radius: 8px;
    text-align: center;
    font-style: italic;
}

/* Footer */
.footer {
    text-align: center;
    color: #737968 !important;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- LOGIN AND REGISTRATION ----------------

if not st.session_state.logged_in:

    st.markdown("<br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown(
            "<h1 style='text-align:center;'>🎓 Smart Student Success</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<p style='text-align:center;'>"
            "Your journey towards academic excellence"
            "</p>",
            unsafe_allow_html=True
        )

        st.markdown(
            f"<div class='quote-box'>{random.choice(quotes)}</div>",
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(
            ["Login", "Create Account"]
        )

        # LOGIN

        with login_tab:

            st.subheader("Welcome Back!")

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_button:

                    if not username or not password:
                        st.warning(
                            "Please enter your username and password."
                        )

                    else:

                        success, student_id, name = login_student(
                            username, password
                        )

                        if success:

                            st.session_state.logged_in = True
                            st.session_state.student_id = student_id
                            st.session_state.student_name = name

                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Invalid username or password.")

        # REGISTRATION

        with register_tab:

            st.subheader("Create Your Account")

            with st.form("register_form"):

                name = st.text_input("Full Name")

                email = st.text_input("Email Address")

                username = st.text_input("Choose Username")

                password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_button:

                    if not all([
                        name.strip(),
                        email.strip(),
                        username.strip(),
                        password,
                        confirm_password
                    ]):
                        st.warning("Please fill in all fields.")

                    elif "@" not in email or "." not in email:
                        st.error("Please enter a valid email address.")

                    elif password != confirm_password:
                        st.error("Passwords do not match.")

                    elif len(password) < 8:
                        st.error(
                            "Password must contain at least 8 characters."
                        )

                    else:

                        success, message = register_student(
                            name.strip(),
                            email.strip(),
                            username.strip(),
                            password
                        )

                        if success:
                            st.success(message)
                            st.info("You can now log in.")

                        else:
                            st.error(message)

        st.markdown(
            "<div class='footer'>"
            "Smart Student Success | Academic Management System"
            "</div>",
            unsafe_allow_html=True
        )


# ---------------- DASHBOARD ----------------

else:

    # SIDEBAR

    st.sidebar.title("🎓 Smart Student Success")

    st.sidebar.markdown("---")

    st.sidebar.success(
        f"Welcome, {st.session_state.student_name}!"
    )

    st.sidebar.markdown("### Your Academic Space")

    st.sidebar.write(
        "Manage your learning journey and track your progress."
    )

    st.sidebar.markdown("---")

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.student_name = ""
        st.session_state.student_id = None

        st.rerun()

    # MAIN DASHBOARD

    st.title("Welcome to Your Dashboard")

    st.subheader(
        f"Hello, {st.session_state.student_name}!"
    )

    st.markdown(
        f"<div class='quote-box'>{random.choice(quotes)}</div>",
        unsafe_allow_html=True
    )

    st.write(
        "Your personal space to manage academic activities, "
        "monitor performance and achieve your goals."
    )

    st.divider()

    st.subheader("Your Academic Journey")

    # NAVIGATION CARD FUNCTION

    def dashboard_card(title, description, button_text, page, key):

        with st.container(border=True):

            st.markdown(
                f"""
                <div class="dashboard-card">
                    <h3>{title}</h3>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                button_text,
                key=key,
                use_container_width=True
            ):
                st.switch_page(page)

    # FIRST ROW

    col1, col2 = st.columns(2)

    with col1:

        dashboard_card(
            "📚 Subjects",
            "Add, manage and organise your academic subjects.",
            "Open Subjects →",
            "pages/1_Subjects.py",
            "subjects_button"
        )

    with col2:

        dashboard_card(
            "🗓️ Study Planner",
            "Organise your tasks, manage deadlines and plan study hours.",
            "Open Study Planner →",
            "pages/2_Study_Planner.py",
            "planner_button"
        )

    # SECOND ROW

    col3, col4 = st.columns(2)

    with col3:

        dashboard_card(
            "📝 Quiz System",
            "Test your knowledge and track your quiz scores.",
            "Open Quiz System →",
            "pages/3_Quiz.py",
            "quiz_button"
        )

    with col4:

        dashboard_card(
            "📊 Performance Analytics",
            "Understand your academic progress through interactive charts.",
            "Open Analytics →",
            "pages/4_Analytics.py",
            "analytics_button"
        )

    # THIRD ROW

    col5, col6 = st.columns(2)

    with col5:

        dashboard_card(
            "💡 Smart Recommendations",
            "Receive suggestions to improve your learning.",
            "View Recommendations →",
            "pages/5_Recommendations.py",
            "recommendations_button"
        )

    with col6:

        dashboard_card(
            "📄 Performance Report",
            "Generate and download your academic performance report.",
            "Open Performance Report →",
            "pages/6_Performance_Report.py",
            "report_button"
        )

    st.divider()

    st.markdown(
        "<div class='footer'>"
        "Smart Student Success | Learn • Improve • Achieve"
        "</div>",
        unsafe_allow_html=True
    )