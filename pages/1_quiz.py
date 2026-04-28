import streamlit as st
from data.mock_reqs import get_skill_options, get_categories, get_locations, LEVELS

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

preferred_locations = []
if work_style in ("On-site", "Flexible"):
    locs = get_locations()
    if locs:
        st.caption("📍 Where would you like to work?")
        preferred_locations = st.multiselect(
            "Preferred office locations",
            options=locs,
            default=[],
            placeholder="Any location — leave blank to see all",
            label_visibility="collapsed",
        )

st.subheader("6. Which best describes where you're coming from?")
st.caption("This helps us match you more fairly — there are no wrong answers.")
career_path = st.radio(
    "Career path",
    options=[
        "Established in my field",
        "Pivoting to something new",
        "Returning from time away",
        "Early in my journey",
        "Self-taught or non-traditional background",
    ],
    index=0,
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
            "preferred_locations": preferred_locations,
            "career_path": career_path,
        }
        st.session_state.quiz_complete = True
        st.switch_page("pages/2_resume.py")
