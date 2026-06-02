import streamlit as st

quiz_page = st.Page("pages/1_quiz.py", title="Career Quiz", icon=":material/quiz:")
resume_page = st.Page("pages/2_resume.py", title="Upload Resume", icon=":material/upload_file:")
results_page = st.Page("pages/3_results.py", title="Your Matches", icon=":material/star:")

pg = st.navigation([quiz_page, resume_page, results_page])

st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/f/ff/Snowflake_Logo.svg", width=200)
st.sidebar.title("Snowflake Career Match App")
st.sidebar.caption("Find the role that fits you best")

if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "resume_keywords" not in st.session_state:
    st.session_state.resume_keywords = set()
if "quiz_complete" not in st.session_state:
    st.session_state.quiz_complete = False
if "career_path" not in st.session_state:
    st.session_state.career_path = "Established in my field"

pg.run()
