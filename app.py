import html
import streamlit as st
import pandas as pd

from database.db import (
    create_tables,
    add_student,
    get_students,
    save_quiz_result,
    get_student_results
)

from modules.syllabus import (
    get_classes,
    get_chapters,
    get_topics
)

from modules.explanation import get_explanation
from modules.ai_engine import ask_doubt
from modules.quiz import get_quiz, calculate_score


# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Bio Lab",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

create_tables()


# ==========================================
# PROFESSIONAL LIGHT THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #f5f8ff, #eef4ff);
    color: #172554;
}

header[data-testid="stHeader"] {
    background: rgba(255,255,255,0.8);
}

[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #dce6f5;
}

[data-testid="stSidebar"] * {
    color: #172554;
}

.main-title {
    font-size: 43px;
    font-weight: 900;
    color: #2563eb;
    letter-spacing: -1px;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

.hero {
    background: linear-gradient(120deg, #2563eb, #7c3aed);
    padding: 32px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #e0e7ff;
    font-size: 16px;
}

.feature-card {
    background: white;
    padding: 22px;
    border-radius: 17px;
    border: 1px solid #dbeafe;
    box-shadow: 0 5px 18px rgba(37,99,235,0.06);
    min-height: 145px;
    margin-bottom: 15px;
}

.feature-card h3 {
    color: #2563eb;
}

.feature-card p {
    color: #64748b;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dbeafe;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 4px 12px rgba(37,99,235,0.05);
}

.stButton button {
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 43px;
}

.stButton button:hover {
    color: white;
    border: 1px solid #2563eb;
}

input, textarea {
    border-radius: 10px !important;
}

h1, h2, h3 {
    color: #172554;
}

hr {
    border-color: #dbeafe;
}

.login-box {
    background: white;
    padding: 25px;
    border-radius: 20px;
    border: 1px solid #dbeafe;
}

.footer {
    text-align: center;
    color: #64748b;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "student_id": None,
    "student_name": "",
    "student_class": "Class 11",
    "page": "Dashboard",
    "quiz_questions": [],
    "quiz_topic": "",
    "quiz_source": "",
    "quiz_submitted": False,
    "quiz_result": None,
    "quiz_error": "",
    "quiz_generation_id": 0,
    "last_explanation": "",
    "last_ai_answer": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# HEADER
# ==========================================

def header():
    st.markdown("""
    <div class="main-title">🧬 AI BIO LAB</div>
    <div class="subtitle">
        Your Intelligent CBSE / NCERT Biology Learning Platform
    </div>
    """, unsafe_allow_html=True)

    st.divider()


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

students = get_students()

if st.session_state.student_id is None:

    st.markdown("""
    <div class="hero">
        <h1>Welcome to AI Bio Lab 🧬</h1>
        <p>
        Learn Biology with Artificial Intelligence.
        Explore NCERT chapters, understand concepts
        and practice smart quizzes.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")

    with left:

        st.markdown("### 🔐 Student Login")

        st.write("Select your registered student profile.")

        if students:

            student_options = {
                f"{row[1]} | {row[2]}": row
                for row in students
            }

            selected_name = st.selectbox(
                "Select Student",
                list(student_options.keys()),
                key="login_student"
            )

            if st.button(
                "Login to AI Bio Lab",
                width="stretch"
            ):

                selected = student_options[selected_name]

                st.session_state.student_id = selected[0]
                st.session_state.student_name = selected[1]
                st.session_state.student_class = selected[2]

                st.session_state.page = "Dashboard"

                st.rerun()

        else:
            st.info("No student profile found. Please register first.")

    with right:

        st.markdown("### 📝 New Student Registration")

        with st.form("new_registration"):

            name = st.text_input(
                "Full Name",
                placeholder="Enter your name"
            )

            student_class = st.selectbox(
                "Select Class",
                get_classes()
            )

            submitted = st.form_submit_button(
                "Create Student Profile",
                width="stretch"
            )

            if submitted:

                if not name.strip():
                    st.error("Please enter your name.")

                else:

                    new_id = add_student(
                        name.strip(),
                        student_class
                    )

                    st.session_state.student_id = new_id
                    st.session_state.student_name = name.strip()
                    st.session_state.student_class = student_class

                    st.success("Registration successful!")

                    st.rerun()

    st.divider()

    st.subheader("Why Choose AI Bio Lab?")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="feature-card">
        <h3>🧠 AI Tutor</h3>
        <p>Understand difficult Biology concepts with AI explanations.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
        <h3>📚 NCERT Learning</h3>
        <p>Explore Class 11 and Class 12 Biology chapters.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
        <h3>📝 Smart Quiz</h3>
        <p>Practice MCQs and analyse your learning performance.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
    AI Bio Lab | Smart Biology Learning Platform
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# ==========================================
# STUDENT INFORMATION
# ==========================================

student_id = st.session_state.student_id
student_name = st.session_state.student_name
student_class = st.session_state.student_class

results = get_student_results(student_id)

total_quizzes = len(results)
total_questions = sum(row[2] for row in results)
total_correct = sum(row[1] for row in results)

accuracy = (
    total_correct / total_questions * 100
    if total_questions else 0
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🧬 AI BIO LAB")
    st.caption("Smart Biology Learning")

    st.divider()

    st.markdown("### 👨‍🎓 Student Profile")

    st.success(student_name)

    st.write(f"Class: *{student_class}*")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "AI Biology Tutor",
            "Chapter Explorer",
            "Practice Quiz",
            "Ask AI",
            "My Performance"
        ],
        key="navigation"
    )

    st.divider()

    st.caption("CBSE / NCERT Biology")

    if st.button("Logout", width="stretch"):

        for key in [
            "student_id",
            "student_name",
            "student_class"
        ]:
            st.session_state[key] = None if key == "student_id" else ""

        st.session_state.quiz_questions = []
        st.session_state.quiz_submitted = False
        st.session_state.quiz_result = None
        st.session_state.last_explanation = ""
        st.session_state.last_ai_answer = ""

        st.rerun()


# ==========================================
# DASHBOARD
# ==========================================

header()

if page == "Dashboard":

    st.markdown(f"""
    <div class="hero">
        <h1>Hello, {html.escape(student_name)} 👋</h1>
        <p>Welcome back to your Biology learning dashboard.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Your Learning Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Your Class", student_class)
    c2.metric("Total Quizzes", total_quizzes)
    c3.metric("Questions Attempted", total_questions)
    c4.metric("Accuracy", f"{accuracy:.1f}%")

    st.divider()

    st.subheader("🚀 Explore Learning Features")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("""
        <div class="feature-card">
        <h3>🧠 AI Biology Tutor</h3>
        <p>Get detailed Biology explanations in Hindi,
        English and Hinglish.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
        <h3>📚 Chapter Explorer</h3>
        <p>Explore NCERT Biology chapters and topics
        from Class 11 and 12.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown("""
        <div class="feature-card">
        <h3>📝 Practice Quiz</h3>
        <p>Generate Biology MCQs and test your knowledge.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="feature-card">
        <h3>💬 Ask AI</h3>
        <p>Ask your Biology doubts and get AI-powered answers.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("📖 Recent Learning Activity")

    if results:

        df = pd.DataFrame(
            results,
            columns=["Topic", "Score", "Total", "Date"]
        )

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("Complete your first quiz to see your activity.")


# ==========================================
# CHAPTER EXPLORER
# ==========================================

elif page == "Chapter Explorer":

    st.title("📚 NCERT Chapter Explorer")

    selected_class = st.selectbox(
        "Select Class",
        get_classes(),
        index=get_classes().index(student_class)
        if student_class in get_classes() else 0,
        key="explorer_class"
    )

    chapters = get_chapters(selected_class)

    if chapters:

        chapter = st.selectbox(
            "Select Chapter",
            chapters,
            key="explorer_chapter"
        )

        topics = get_topics(selected_class, chapter)

        st.markdown(f"### 📖 {chapter}")

        if topics:

            st.write("Available Topics")

            for i, topic in enumerate(topics, 1):
                st.markdown(f"*{i}.* {topic}")

            selected_topic = st.selectbox(
                "Choose a topic",
                topics,
                key="explorer_topic"
            )

            st.info(f"Selected topic: {selected_topic}")

        else:
            st.warning("No topics available for this chapter.")

    else:
        st.warning("No chapters found for this class.")


# ==========================================
# AI BIOLOGY TUTOR
# ==========================================

elif page == "AI Biology Tutor":

    st.title("🧠 AI Biology Tutor")

    st.write(
        "Learn complex Biology topics with AI-generated explanations."
    )

    selected_class = st.selectbox(
        "Select Class",
        get_classes(),
        index=get_classes().index(student_class)
        if student_class in get_classes() else 0,
        key="tutor_class"
    )

    chapters = get_chapters(selected_class)

    if chapters:

        chapter = st.selectbox(
            "Select Chapter",
            chapters,
            key="tutor_chapter"
        )

        topics = get_topics(selected_class, chapter)

        if topics:

            topic = st.selectbox(
                "Select Topic",
                topics,
                key="tutor_topic"
            )

            language = st.selectbox(
                "Explanation Language",
                ["Simple English", "Hindi", "Hinglish"]
            )

            if st.button(
                "✨ Generate AI Explanation",
                width="stretch"
            ):

                with st.spinner("Preparing your Biology lesson..."):

                    explanation = get_explanation(
                        topic,
                        selected_class,
                        language
                    )

                    st.session_state.last_explanation = explanation

                    st.session_state.explanation_topic = topic

            if st.session_state.last_explanation:

                st.divider()

                st.subheader(
                    st.session_state.get(
                        "explanation_topic",
                        "AI Explanation"
                    )
                )

                st.markdown(
                    st.session_state.last_explanation
                )

        else:
            st.warning("Topics not available.")

    else:
        st.warning("Chapters not available.")


# ==========================================
# PRACTICE QUIZ
# ==========================================

elif page == "Practice Quiz":

    st.title("📝 Smart Biology Quiz")

    selected_class = st.selectbox(
        "Select Class",
        get_classes(),
        index=get_classes().index(student_class)
        if student_class in get_classes() else 0,
        key="quiz_class"
    )

    chapters = get_chapters(selected_class)

    if chapters:

        chapter = st.selectbox(
            "Select Chapter",
            chapters,
            key="quiz_chapter"
        )

        topics = get_topics(selected_class, chapter)

        if topics:

            topic = st.selectbox(
                "Select Topic",
                topics,
                key="quiz_topic_select"
            )

            count = st.selectbox(
                "Number of Questions",
                [5, 10, 15]
            )

            if st.button(
                "🚀 Generate Quiz",
                width="stretch"
            ):

                with st.spinner("Generating questions..."):

                    questions, source = get_quiz(
                        topic,
                        selected_class,
                        count
                    )

                st.session_state.quiz_questions = questions
                st.session_state.quiz_topic = topic
                st.session_state.quiz_source = source
                st.session_state.quiz_submitted = False
                st.session_state.quiz_result = None
                st.session_state.quiz_error = ""
                st.session_state.quiz_generation_id += 1

                if not questions:
                    st.session_state.quiz_error = (
                        "Could not generate questions. Start Ollama and make sure "
                        "the llama3.2:3b model is installed, then try again."
                    )

                st.rerun()

        else:
            st.warning("No topics available.")

    else:
        st.warning("No chapters available.")

    if st.session_state.quiz_error:
        st.error(st.session_state.quiz_error)

    questions = st.session_state.quiz_questions

    if questions:

        st.divider()

        st.caption(
            f"Question Source: {st.session_state.quiz_source}"
        )

        if not st.session_state.quiz_submitted:

            with st.form("biology_quiz_form"):

                answers = {}

                for i, question in enumerate(questions):

                    st.markdown(
                        f"### Q{i + 1}. {question['question']}"
                    )

                    options = question["options"]

                    answers[i] = st.radio(
                        "Choose your answer",
                        options,
                        index=None,
                        key=f"answer_{st.session_state.quiz_generation_id}_{i}"
                    )

                    st.divider()

                submitted = st.form_submit_button(
                    "Submit Quiz",
                    width="stretch"
                )

                if submitted:

                    answer_indexes = {}

                    for i, question in enumerate(questions):

                        selected = answers[i]

                        if selected is not None:

                            answer_indexes[i] = (
                                question["options"].index(selected)
                            )

                    score = calculate_score(
                        questions,
                        answer_indexes
                    )

                    st.session_state.quiz_result = score
                    st.session_state.quiz_submitted = True

                    save_quiz_result(
                        student_id,
                        st.session_state.quiz_topic,
                        score,
                        len(questions)
                    )

                    st.rerun()

        else:

            score = st.session_state.quiz_result

            st.subheader("🏆 Your Quiz Result")

            c1, c2 = st.columns(2)

            c1.metric(
                "Your Score",
                f"{score}/{len(questions)}"
            )

            c2.metric(
                "Accuracy",
                f"{score / len(questions) * 100:.1f}%"
            )

            st.progress(score / len(questions))

            if score == len(questions):
                st.success("Excellent! All answers are correct.")

            elif score >= len(questions) / 2:
                st.info("Good work! Keep practising.")

            else:
                st.warning("Keep learning and try again.")

            st.subheader("📖 Answer Review")

            for i, question in enumerate(questions):

                correct = question["answer"]

                st.markdown(
                    f"*Q{i + 1}. {question['question']}*"
                )

                st.write(
                    f"Correct Answer: {question['options'][correct]}"
                )

                st.caption(question["explanation"])

                st.divider()

            if st.button("Start New Quiz"):

                st.session_state.quiz_questions = []
                st.session_state.quiz_submitted = False
                st.session_state.quiz_result = None
                st.session_state.quiz_error = ""

                st.rerun()


# ==========================================
# ASK AI
# ==========================================

elif page == "Ask AI":

    st.title("💬 Ask AI Biology Tutor")

    st.write(
        "Ask any question related to CBSE / NCERT Biology."
    )

    question = st.text_area(
        "Your Biology Question",
        placeholder="Example: Explain DNA replication in simple language."
    )

    if st.button(
        "✨ Ask AI",
        width="stretch"
    ):

        if question.strip():

            with st.spinner("AI is thinking..."):

                answer = ask_doubt(
                    question,
                    student_class
                )

            st.session_state.last_ai_answer = answer

        else:
            st.warning("Please enter a question.")

    if st.session_state.last_ai_answer:

        st.divider()

        st.subheader("AI Answer")

        st.markdown(
            st.session_state.last_ai_answer
        )


# ==========================================
# PERFORMANCE
# ==========================================

elif page == "My Performance":

    st.title("📊 My Learning Performance")

    if not results:

        st.info(
            "Complete your first quiz to see your performance."
        )

    else:

        df = pd.DataFrame(
            results,
            columns=["Topic", "Score", "Total", "Date"]
        )

        df["Accuracy"] = (
            df["Score"] / df["Total"] * 100
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Quizzes", total_quizzes)
        c2.metric("Correct Answers", total_correct)
        c3.metric("Overall Accuracy", f"{accuracy:.1f}%")

        st.divider()

        st.subheader("📈 Topic-wise Performance")

        st.bar_chart(
            df,
            x="Topic",
            y="Accuracy",
            y_label="Accuracy (%)",
            color="#3b82f6"
        )

        st.subheader("Quiz History")

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    🧬 <b>AI BIO LAB</b><br>
    Intelligent CBSE Biology Learning Platform<br>
    Built with Python | Streamlit | SQLite | Ollama
</div>
""", unsafe_allow_html=True)
