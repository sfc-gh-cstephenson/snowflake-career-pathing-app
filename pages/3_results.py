import streamlit as st
import altair as alt
from data.mock_reqs import get_open_reqs
from data.matching import compute_match_scores, get_recommendations, TIER_META

st.title(":material/star: Your Matches")

if not st.session_state.get("quiz_complete"):
    st.warning("Please complete the **Career Quiz** first.")
    st.stop()

reqs = get_open_reqs()
results = compute_match_scores(
    st.session_state.quiz_answers,
    st.session_state.get("resume_keywords", set()),
    reqs,
)

top_n = results.head(5)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Top Match Score", f"{top_n.iloc[0]['MATCH_SCORE']}%")
col2.metric("Roles Analyzed", len(results))
col3.metric("Resume Keywords Used", len(st.session_state.get("resume_keywords", set())))
excellent_count = len(results[results["TIER"] == "Excellent Match"])
col4.metric("Excellent Match", excellent_count)

st.caption(
    "These scores reflect how closely your current interests, skills, and experience align with "
    "role requirements. Match results do not guarantee an interview or job offer, and we understand "
    "that algorithms cannot fully capture the diverse backgrounds and experiences of qualified candidates. "
    "We always recommend applying directly to the roles you feel would be a good fit at "
    "[careers.snowflake.com](https://careers.snowflake.com)."
)

with st.expander("Match tier guide", expanded=False):
    for tier_name, meta in TIER_META.items():
        st.markdown(f"{meta['icon']} **{tier_name}** — {meta['description']}")

st.subheader("Top 5 Role Matches")
st.info("These are your top 5 role matches based on your quiz and resume. You are not limited to these roles — explore all open positions and apply to any role at [careers.snowflake.com](https://careers.snowflake.com).")

for i, row in top_n.iterrows():
    tier = row["TIER"]
    meta = TIER_META[tier]
    with st.container(border=True):
        c1, c2 = st.columns([3, 1])
        c1.markdown(f"{meta['icon']} **{row['TITLE']}**")
        c1.caption(f"{row['DEPARTMENT']} · {row['TEAM']} · {row['LOCATION']}{'  :material/home:' if row['REMOTE'] else ''}")
        c2.markdown(f"<div style='text-align:center'><span style='background:{meta['color']};color:#fff;padding:4px 12px;border-radius:12px;font-size:0.85em;font-weight:600'>{tier}</span></div>", unsafe_allow_html=True)
        c2.metric("Match", f"{row['MATCH_SCORE']}%")

        with st.expander("Details & Recommendations"):
            st.write(row["DESCRIPTION"])
            st.caption(f"Required skills: {row['SKILLS']}")
            if row.get("APPLY_URL"):
                st.link_button("Apply now", row["APPLY_URL"], type="primary")

            breakdown = {
                "Skill fit": row["SKILL_FIT"],
                "Category fit": row["CATEGORY_FIT"],
                "Level fit": row["LEVEL_FIT"],
                "Resume fit": row["RESUME_FIT"],
            }
            bar_df = [{"Dimension": k, "Score": v} for k, v in breakdown.items()]
            chart = (
                alt.Chart(alt.Data(values=bar_df))
                .mark_bar()
                .encode(
                    x=alt.X("Score:Q", scale=alt.Scale(domain=[0, 100])),
                    y=alt.Y("Dimension:N", sort="-x"),
                    color=alt.value(meta["color"]),
                )
                .properties(height=160)
            )
            st.altair_chart(chart, use_container_width=True)

            st.markdown("---")
            st.markdown("**:material/lightbulb: Recommendations to strengthen your fit**")
            recs = get_recommendations(
                row.to_dict(),
                st.session_state.quiz_answers,
                st.session_state.get("resume_keywords", set()),
            )
            for rec in recs:
                st.markdown(f"- {rec}")


