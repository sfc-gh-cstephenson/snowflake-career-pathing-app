import re
import pandas as pd


def extract_keywords_from_text(text: str) -> set:
    words = re.findall(r"[A-Za-z+#/.]+(?:\s[A-Za-z+#/.]+)?", text.lower())
    stopwords = {
        "a", "an", "the", "and", "or", "in", "on", "at", "to", "for", "of",
        "with", "by", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "i", "me", "my", "we", "our", "you",
        "your", "he", "she", "it", "they", "them", "this", "that", "these",
        "those", "from", "as", "but", "not", "so", "if", "up", "out",
        "about", "into", "over", "after", "am", "can", "also", "than",
        "very", "just", "more", "most", "other", "some", "such", "no",
        "each", "which", "their", "its", "any", "all", "both", "through",
    }
    return {w for w in words if len(w) > 1 and w not in stopwords}


def compute_match_scores(quiz_answers: dict, resume_keywords: set, reqs_df: pd.DataFrame) -> pd.DataFrame:
    results = []
    user_skills = {s.strip().lower() for s in quiz_answers.get("skills", [])}
    user_interests = {t.strip().lower() for t in quiz_answers.get("interests", [])}
    user_level = quiz_answers.get("level", "")
    user_work_style = quiz_answers.get("work_style", "")
    user_categories = {c.lower() for c in quiz_answers.get("categories", [])}

    for _, row in reqs_df.iterrows():
        req_skills = {s.strip().lower() for s in row["SKILLS"].split(",")}
        req_tags = {t.strip().lower() for t in row.get("INTEREST_TAGS", "").split(",") if t.strip()}
        req_level = row["LEVEL"].lower()
        req_category = row["CATEGORY"].lower()

        skill_score = 0
        if user_skills:
            overlap = user_skills & req_skills
            skill_score = len(overlap) / max(len(req_skills), 1)

        interest_score = 0
        if user_interests:
            overlap = user_interests & req_tags
            interest_score = len(overlap) / max(len(req_tags), 1)

        level_map = {"entry": 0, "mid": 1, "senior": 2, "staff": 3}
        level_score = 0
        if user_level:
            diff = abs(level_map.get(user_level.lower(), 1) - level_map.get(req_level, 1))
            level_score = max(0, 1 - diff * 0.25)

        category_score = 1.0 if req_category in user_categories else 0.0

        remote_score = 0
        if user_work_style == "Remote" and row["REMOTE"]:
            remote_score = 1.0
        elif user_work_style == "On-site" and not row["REMOTE"]:
            remote_score = 1.0
        elif user_work_style == "Flexible":
            remote_score = 0.8

        resume_score = 0
        if resume_keywords:
            combined_text = f"{row['SKILLS']} {row['DESCRIPTION']} {row['INTEREST_TAGS']}".lower()
            combined_tokens = set(combined_text.split())
            overlap = resume_keywords & combined_tokens
            resume_score = min(len(overlap) / 5, 1.0)

        total = (
            skill_score * 0.30
            + interest_score * 0.25
            + level_score * 0.10
            + category_score * 0.15
            + remote_score * 0.05
            + resume_score * 0.10
            + 0.05
        )

        results.append({
            "REQ_ID": row["REQ_ID"],
            "TITLE": row["TITLE"],
            "TEAM": row["TEAM"],
            "DEPARTMENT": row["DEPARTMENT"],
            "LEVEL": row["LEVEL"],
            "LOCATION": row["LOCATION"],
            "REMOTE": row["REMOTE"],
            "CATEGORY": row["CATEGORY"],
            "DESCRIPTION": row["DESCRIPTION"],
            "SKILLS": row["SKILLS"],
            "INTEREST_TAGS": row.get("INTEREST_TAGS", ""),
            "APPLY_URL": row.get("APPLY_URL", ""),
            "MATCH_SCORE": round(total * 100, 1),
            "SKILL_FIT": round(skill_score * 100, 1),
            "INTEREST_FIT": round(interest_score * 100, 1),
            "LEVEL_FIT": round(level_score * 100, 1),
            "CATEGORY_FIT": round(category_score * 100, 1),
            "RESUME_FIT": round(resume_score * 100, 1),
        })

    df = pd.DataFrame(results).sort_values("MATCH_SCORE", ascending=False).reset_index(drop=True)
    df["TIER"] = df["MATCH_SCORE"].apply(get_match_tier)
    return df


TIER_THRESHOLDS = {
    "Must Interview": 70,
    "Good Match": 45,
    "Emerging Fit": 0,
}


def get_match_tier(score: float) -> str:
    if score >= TIER_THRESHOLDS["Must Interview"]:
        return "Must Interview"
    if score >= TIER_THRESHOLDS["Good Match"]:
        return "Good Match"
    return "Emerging Fit"


TIER_META = {
    "Must Interview": {
        "icon": ":material/verified:",
        "color": "#22c55e",
        "description": "Strong alignment across skills, interests, and experience. You bring a lot of what this role is looking for.",
    },
    "Good Match": {
        "icon": ":material/thumb_up:",
        "color": "#29B5E8",
        "description": "Solid overlap in several areas. A few growth opportunities could make this an even stronger fit.",
    },
    "Emerging Fit": {
        "icon": ":material/trending_up:",
        "color": "#f59e0b",
        "description": "This role is a stretch opportunity — your unique background may bring fresh perspective, and targeted growth can close the gap.",
    },
}


def get_recommendations(row: dict, quiz_answers: dict, resume_keywords: set) -> list[str]:
    recs = []
    user_skills = {s.strip().lower() for s in quiz_answers.get("skills", [])}
    req_skills = {s.strip().lower() for s in row.get("SKILLS", "").split(",") if s.strip()}
    missing_skills = req_skills - user_skills
    if missing_skills:
        top_missing = sorted(missing_skills)[:4]
        recs.append(f"**Grow in these areas:** {', '.join(top_missing)}. Snowflake certifications, community projects, or even self-directed learning all count — there's no single right path to building expertise.")

    user_interests = {t.strip().lower() for t in quiz_answers.get("interests", [])}
    req_tags = {t.strip().lower() for t in row.get("INTEREST_TAGS", "").split(",") if t.strip()}
    missing_interests = req_tags - user_interests
    if missing_interests:
        recs.append(f"**Broaden your exposure:** {', '.join(sorted(missing_interests)[:3])}. Blogs, meetups, open-source contributions, or volunteering in these spaces all demonstrate genuine curiosity.")

    level_map = {"entry": 0, "mid": 1, "senior": 2, "staff": 3}
    user_lvl = level_map.get(quiz_answers.get("level", "").lower(), 1)
    req_lvl = level_map.get(row.get("LEVEL", "").lower(), 1)
    if req_lvl > user_lvl:
        recs.append("**Showcase your impact:** Leadership takes many forms — mentoring, community contributions, cross-functional work, or navigating career transitions all demonstrate the kind of influence this role values.")
    elif req_lvl < user_lvl:
        recs.append("**Leverage your depth:** Your broader experience is an asset. Emphasize how your background — including any career pivots or breaks — gives you a unique lens on this problem space.")

    if not resume_keywords:
        recs.append("**Add your resume (optional):** A resume can uncover additional strengths the quiz didn't capture. Non-traditional formats are welcome — what matters is the substance, not the gaps.")

    if row.get("REMOTE") and quiz_answers.get("work_style") != "Remote":
        recs.append("**Consider remote flexibility:** This role supports remote work. Experience collaborating across distributed teams — in any context — is a plus.")
    elif not row.get("REMOTE") and quiz_answers.get("work_style") == "Remote":
        recs.append("**Explore location options:** This role is primarily on-site. If you're open to hybrid or relocation, mentioning that flexibility can help.")

    if not recs:
        recs.append("**You're a strong fit!** Tailor your application to highlight the projects, experiences, and perspectives that make you uniquely suited for this role.")

    return recs
