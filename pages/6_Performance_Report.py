
import streamlit as st
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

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
    page_title="Performance Report",
    page_icon="📄",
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

.report-card {
    background-color: #E9E9DD;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #D5D8C8;
}

.stButton button,
.stDownloadButton button {
    background-color: #596B50 !important;
    color: white !important;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #3F503B !important;
    color: white !important;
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
student_name = st.session_state.get("student_name", "Student")


# ---------------- INITIALIZE DATABASE ----------------

initialize_subjects()
initialize_tasks()
initialize_quiz()


# ---------------- RETRIEVE DATA ----------------

subjects = get_subjects(student_id)
tasks = get_tasks(student_id)
quiz_history = get_quiz_history(student_id)


# ---------------- CALCULATE PERFORMANCE ----------------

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
    completed_tasks / total_tasks * 100
    if total_tasks else 0
)


# ---------------- PAGE HEADING ----------------

st.title("📄 Academic Performance Report")

st.write(
    "Generate a professional report of your academic "
    "activities and performance."
)

st.divider()


# ---------------- PERFORMANCE SUMMARY ----------------

st.subheader("Performance Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Subjects", total_subjects)
col2.metric("Total Tasks", total_tasks)
col3.metric("Completed Tasks", completed_tasks)
col4.metric("Average Quiz Score", f"{average_score:.1f}%")

col1, col2, col3 = st.columns(3)

col1.metric("Pending Tasks", pending_tasks)
col2.metric("Task Completion", f"{completion_percentage:.1f}%")
col3.metric("Planned Study Hours", f"{total_study_hours:.1f} hrs")

st.divider()


# ---------------- SUBJECT OVERVIEW ----------------

st.subheader("Subject Overview")

if subjects:

    for subject in subjects:

        st.markdown(
            f"""
            <div class="report-card">
                <b>{escape(str(subject[2]))}</b><br>
                Subject Code: {escape(str(subject[3] or "Not specified"))}<br>
                Target Study Hours: {subject[4]} hours
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")

else:

    st.info("No subjects have been added yet.")


# ---------------- TASK OVERVIEW ----------------

st.subheader("Study Task Overview")

if tasks:

    for task in tasks:

        with st.container(border=True):

            st.markdown(f"**{task[1]}**")

            col1, col2 = st.columns(2)

            col1.write(f"Subject: {task[2]}")
            col1.write(f"Deadline: {task[3]}")

            col2.write(f"Study Hours: {task[4]}")
            col2.write(f"Status: {task[5]}")

else:

    st.info("No study tasks available.")


# ---------------- QUIZ OVERVIEW ----------------

st.subheader("Quiz Performance")

if quiz_history:

    for quiz in quiz_history:

        with st.container(border=True):

            st.markdown(f"**{quiz[1]}**")

            col1, col2 = st.columns(2)

            col1.metric(
                "Score",
                f"{quiz[2]}/{quiz[3]}"
            )

            col2.metric(
                "Percentage",
                f"{quiz[4]:.1f}%"
            )

            st.caption(f"Attempted: {quiz[5]}")

else:

    st.info("No quiz attempts available.")


st.divider()


# ---------------- PDF GENERATION FUNCTION ----------------

def generate_pdf():

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#465442"),
        alignment=TA_CENTER,
        fontSize=21,
        leading=26,
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#596B50"),
        alignment=TA_CENTER,
        fontSize=13,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#465442"),
        fontSize=13,
        spaceBefore=16,
        spaceAfter=9
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        parent=styles["Normal"],
        fontSize=9,
        leading=13
    )

    cell_style = ParagraphStyle(
        "TableCell",
        parent=normal_style,
        fontSize=8,
        leading=11
    )

    header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        textColor=colors.white,
        fontName="Helvetica-Bold"
    )

    content = []

    # ---------------- REPORT TITLE ----------------

    content.append(
        Paragraph("SMART STUDENT SUCCESS", title_style)
    )

    content.append(
        Paragraph(
            "Academic Performance Report",
            subtitle_style
        )
    )

    content.append(Spacer(1, 10))

    # ---------------- STUDENT DETAILS ----------------

    content.append(
        Paragraph(
            f"<b>Student Name:</b> {escape(str(student_name))}",
            normal_style
        )
    )

    content.append(
        Paragraph(
            f"<b>Report Generated:</b> "
            f"{datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            normal_style
        )
    )

    content.append(Spacer(1, 15))

    # ---------------- SUMMARY TABLE ----------------

    content.append(
        Paragraph("1. Performance Summary", heading_style)
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Subjects", str(total_subjects)],
        ["Total Tasks", str(total_tasks)],
        ["Completed Tasks", str(completed_tasks)],
        ["Pending Tasks", str(pending_tasks)],
        ["Task Completion", f"{completion_percentage:.1f}%"],
        ["Planned Study Hours", f"{total_study_hours:.1f} hours"],
        ["Average Quiz Score", f"{average_score:.1f}%"]
    ]

    # ---------------- SUBJECT TABLE ----------------

    content.append(
        Paragraph("2. Subject Details", heading_style)
    )

    if subjects:

        subject_data = [[
            Paragraph("Subject", header_style),
            Paragraph("Code", header_style),
            Paragraph("Target Hours", header_style)
        ]]

        for subject in subjects:

            subject_data.append([
                Paragraph(escape(str(subject[2])), cell_style),
                Paragraph(escape(str(subject[3] or "-")), cell_style),
                Paragraph(str(subject[4]), cell_style)
            ])

    else:

        subject_data = [
            [Paragraph("No subjects added.", normal_style)]
        ]

    # ---------------- TASK TABLE ----------------

    content.append(
        Paragraph("3. Study Task Details", heading_style)
    )

    if tasks:

        task_data = [[
            Paragraph("Task", header_style),
            Paragraph("Subject", header_style),
            Paragraph("Deadline", header_style),
            Paragraph("Hours", header_style),
            Paragraph("Status", header_style)
        ]]

        for task in tasks:

            task_data.append([
                Paragraph(escape(str(task[1])), cell_style),
                Paragraph(escape(str(task[2])), cell_style),
                Paragraph(escape(str(task[3])), cell_style),
                Paragraph(str(task[4]), cell_style),
                Paragraph(escape(str(task[5])), cell_style)
            ])

    else:

        task_data = [
            [Paragraph("No study tasks available.", normal_style)]
        ]

    # ---------------- QUIZ TABLE ----------------

    content.append(
        Paragraph("4. Quiz Performance Details", heading_style)
    )

    if quiz_history:

        quiz_data = [[
            Paragraph("Subject", header_style),
            Paragraph("Score", header_style),
            Paragraph("Total", header_style),
            Paragraph("Percentage", header_style),
            Paragraph("Date", header_style)
        ]]

        for quiz in quiz_history:

            quiz_data.append([
                Paragraph(escape(str(quiz[1])), cell_style),
                Paragraph(str(quiz[2]), cell_style),
                Paragraph(str(quiz[3]), cell_style),
                Paragraph(f"{quiz[4]:.1f}%", cell_style),
                Paragraph(escape(str(quiz[5])[:10]), cell_style)
            ])

    else:

        quiz_data = [
            [Paragraph("No quiz attempts recorded.", normal_style)]
        ]

    # ---------------- TABLE CREATION ----------------

    def create_table(data, widths):

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#596B50")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#C5CBB9")
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.HexColor("#F5F3E9"),
                    colors.HexColor("#E9E9DD")
                ]
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                7
            )

        ]))

        return table

    # ---------------- ADD TABLES ----------------

    summary_table = create_table(
        summary_data,
        [260, 255]
    )

    content.insert(
        content.index(
            next(
                item for item in content
                if getattr(item, "text", "") == "1. Performance Summary"
            )
        ) + 1,
        summary_table
    )

    # Subject table
    subject_table = create_table(
        subject_data,
        [240, 130, 145] if subjects else [515]
    )

    # Task table
    task_table = create_table(
        task_data,
        [145, 110, 100, 55, 105] if tasks else [515]
    )

    # Quiz table
    quiz_table = create_table(
        quiz_data,
        [140, 65, 65, 105, 140] if quiz_history else [515]
    )

    # Insert tables after their headings
    for index, item in enumerate(content):

        heading_text = getattr(item, "text", "")

        if heading_text == "2. Subject Details":
            content.insert(index + 1, subject_table)
            break

    for index, item in enumerate(content):

        heading_text = getattr(item, "text", "")

        if heading_text == "3. Study Task Details":
            content.insert(index + 1, task_table)
            break

    for index, item in enumerate(content):

        heading_text = getattr(item, "text", "")

        if heading_text == "4. Quiz Performance Details":
            content.insert(index + 1, quiz_table)
            break

    # ---------------- REPORT FOOTER ----------------

    content.append(Spacer(1, 25))

    content.append(
        Paragraph(
            "Small improvements every day lead to better results.",
            ParagraphStyle(
                "Footer",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#596B50")
            )
        )
    )

    # Page number footer
    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(
            colors.HexColor("#596B50")
        )

        canvas.drawCentredString(
            A4[0] / 2,
            25,
            f"Smart Student Success | Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        content,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()


# ---------------- DOWNLOAD REPORT ----------------

st.divider()

st.subheader("Download Your Report")

st.markdown("""
<div class="report-card">
    <b>Your Academic Performance Report</b><br><br>
    The PDF includes your student details, academic summary,
    subjects, study tasks and quiz performance history.
</div>
""", unsafe_allow_html=True)

st.write("")

if st.button(
    "Generate PDF Report",
    use_container_width=True
):

    try:

        pdf_file = generate_pdf()

        st.download_button(
            label="⬇ Download Academic Report",
            data=pdf_file,
            file_name="Smart_Student_Success_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        st.success(
            "Your academic report has been generated successfully!"
        )

    except Exception as error:

        st.error(f"Unable to generate PDF: {error}")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Student Success | Academic Performance Report"
)
