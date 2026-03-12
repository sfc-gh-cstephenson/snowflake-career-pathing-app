import streamlit as st
from data.mock_reqs import get_skill_options, get_categories, LEVELS

st.title(":material/quiz: Career Pathing Quiz")
st.write("Answer a few questions so we can match you with the best open roles at Snowflake.")
st.caption("There are no wrong answers. Whether you're just starting out, returning from a career break, or pivoting into something new \u2014 every path is valued here.")

st.subheader("1. What experience level best describes you?")
level = st.select_slider(
    "Experience level",
    options=LEVELS,
    value="Mid",
    label_visibility="collapsed",
)

st.subheader("2. Which areas interest you most?")
interests = st.pills(
    "Interest areas",
    options=[
        "infrastructure", "databases", "AI", "analytics", "security",
        "frontend", "developer tools", "product strategy", "marketing",
        "data pipelines", "cloud", "writing", "people", "finance",
        "search", "streaming", "performance", "leadership",
    ],
    selection_mode="multi",
    label_visibility="collapsed",
)

st.subheader("3. Which role categories appeal to you?")
categories = st.multiselect(
    "Role categories",
    options=get_categories(),
    default=[],
    label_visibility="collapsed",
)

st.subheader("4. Select skills you have")
skills = st.multiselect(
    "Your skills",
    options=get_skill_options(),
    default=[],
    label_visibility="collapsed",
)

st.subheader("5. What is your preferred work style?")
work_style = st.segmented_control(
    "Work style",
    options=["Remote", "On-site", "Flexible"],
    default="Flexible",
    label_visibility="collapsed",
)

st.divider()

if st.button("Submit Quiz", type="primary", use_container_width=True):
    if not interests and not skills and not categories:
        st.warning("Please answer at least one question about your interests, categories, or skills.")
    else:
        st.session_state.quiz_answers = {
            "level": level,
            "interests": list(interests) if interests else [],
            "categories": categories,
            "skills": skills,
            "work_style": work_style,
        }
        st.session_state.quiz_complete = True
        st.switch_page("pages/2_resume.py")
