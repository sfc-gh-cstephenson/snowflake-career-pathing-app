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
strong_count = len(results[results["TIER"] == "Strong Match"])
col4.metric("Strong Match", strong_count)

st.caption("Scores reflect alignment between your quiz answers and role requirements — not your worth as a candidate. Non-traditional backgrounds, career breaks, and diverse experiences bring value that no algorithm can fully capture.")
st.caption("The keyword identification and match percentage calculations shown here are for informational purposes only and do not reflect how Snowflake evaluates job applications submitted through careers.snowflake.com.")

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
                "Interest fit": row["INTEREST_FIT"],
                "Level fit": row["LEVEL_FIT"],
                "Category fit": row["CATEGORY_FIT"],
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

st.divider()
st.subheader("Match distribution by category")

cat_chart = (
    alt.Chart(results)
    .mark_bar()
    .encode(
        x=alt.X("MATCH_SCORE:Q", bin=alt.Bin(maxbins=10), title="Match score"),
        y=alt.Y("count()", title="Number of roles"),
        color=alt.Color("CATEGORY:N", legend=alt.Legend(title="Category")),
    )
    .properties(height=300)
)
st.altair_chart(cat_chart, use_container_width=True)

st.divider()
st.subheader("All roles")

st.dataframe(
    results[["TITLE", "TEAM", "LEVEL", "LOCATION", "REMOTE", "APPLY_URL"]],
    column_config={
        "TITLE": st.column_config.TextColumn("Role"),
        "TEAM": st.column_config.TextColumn("Team"),
        "LEVEL": st.column_config.TextColumn("Level"),
        "LOCATION": st.column_config.TextColumn("Location"),
        "REMOTE": st.column_config.CheckboxColumn("Remote"),
        "APPLY_URL": st.column_config.LinkColumn("Apply", display_text="Apply"),
    },
    hide_index=True,
    use_container_width=True,
)
