import streamlit as st
from data.mock_reqs import get_categories, get_locations, LEVELS

st.title(":material/quiz: Snowflake Career Match App")
st.write("Answer a few quick questions, and we'll recommend the best roles for you at Snowflake.")
st.caption("There's no \"perfect\" background here. Just like our name, all Snowflakes are unique—so whether you're early in your career, making a pivot, or established in your field, we want to get to know you.")

st.subheader("1. What best describes your level of experience?")
level = st.select_slider(
    "Experience level",
    options=LEVELS,
    value="Mid",
    label_visibility="collapsed",
)

st.subheader("2. Which teams or departments sound most exciting to you?")
categories = st.multiselect(
    "Role categories",
    options=get_categories(),
    default=[],
    label_visibility="collapsed",
)

st.subheader("3. What skills do you bring to the table?")
skills = st.multiselect(
    "Your skills",
    options=[
        "Python", "SQL", "Java", "C++", "JavaScript",
        "Cloud Computing", "Machine Learning", "Data Engineering",
        "Sales", "Account Management", "Product Management",
        "Solution Architecture", "Cybersecurity", "Distributed Systems",
        "APIs", "Kubernetes", "Data Analytics", "Marketing",
        "Project Management", "Technical Support",
    ],
    default=[],
    label_visibility="collapsed",
)

st.subheader("4. Where would you like to work?")
locs = get_locations()
if locs:
    preferred_locations = st.multiselect(
        "Preferred office locations",
        options=locs,
        default=[],
        placeholder="Any location — leave blank to see all",
        label_visibility="collapsed",
    )
else:
    preferred_locations = []

st.subheader("5. Which best describes your career right now?")
st.caption("This helps us create more thoughtful matches — there are no wrong answers.")
career_path = st.radio(
    "Career path",
    options=[
        "Established in my field",
        "Pivoting to something new",
        "Early in my journey",
    ],
    index=0,
    label_visibility="collapsed",
)

st.divider()

if st.button("Submit Quiz", type="primary", use_container_width=True):
    if not skills and not categories:
        st.warning("Please answer at least one question about your categories or skills.")
    else:
        st.session_state.quiz_answers = {
            "level": level,
            "categories": categories,
            "skills": skills,
            "preferred_locations": preferred_locations,
            "career_path": career_path,
        }
        st.session_state.quiz_complete = True
        st.switch_page("pages/2_resume.py")
