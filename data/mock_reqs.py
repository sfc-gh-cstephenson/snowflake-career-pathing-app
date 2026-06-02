import pandas as pd
import streamlit as st
from data.fetch_careers import fetch_jobs, process_jobs

LEVELS = ["Intern", "Entry", "Mid", "Senior"]


@st.cache_data(ttl=3600, show_spinner="Fetching open roles from careers.snowflake.com...")
def get_open_reqs():
    try:
        raw = fetch_jobs()
        rows = process_jobs(raw)
        df = pd.DataFrame(rows)
        if len(df) > 0:
            return df
    except Exception:
        pass
    return pd.DataFrame([
        {"REQ_ID": "SE-1001", "TITLE": "Senior Software Engineer - Cloud Infrastructure", "TEAM": "Engineering", "DEPARTMENT": "Cloud Infrastructure", "LEVEL": "Senior", "LOCATION": "San Mateo, CA", "REMOTE": True, "SKILLS": "Python, Go, Kubernetes, AWS, Distributed Systems", "DESCRIPTION": "Build and scale Snowflake's cloud infrastructure.", "CATEGORY": "Engineering", "INTEREST_TAGS": "infrastructure, scalability, cloud, automation", "APPLY_URL": ""},
        {"REQ_ID": "DS-2001", "TITLE": "Senior Data Scientist", "TEAM": "Data Science", "DEPARTMENT": "Product Analytics", "LEVEL": "Senior", "LOCATION": "San Mateo, CA", "REMOTE": True, "SKILLS": "Python, SQL, Machine Learning, Statistics", "DESCRIPTION": "Drive product decisions through analysis and modeling.", "CATEGORY": "Data Science", "INTEREST_TAGS": "analytics, machine learning, statistics", "APPLY_URL": ""},
        {"REQ_ID": "PM-5001", "TITLE": "Product Manager", "TEAM": "Product", "DEPARTMENT": "AI/ML", "LEVEL": "Mid", "LOCATION": "Bellevue, WA", "REMOTE": True, "SKILLS": "Product Management, SQL, User Research", "DESCRIPTION": "Shape AI platform strategy for Cortex.", "CATEGORY": "Product", "INTEREST_TAGS": "AI, product strategy, user experience", "APPLY_URL": ""},
    ])


def get_skill_options():
    df = get_open_reqs()
    return sorted(set(
        skill.strip()
        for skills in df["SKILLS"]
        for skill in skills.split(",")
    ))


def get_categories():
    return sorted(get_open_reqs()["CATEGORY"].unique().tolist())


def get_teams():
    return sorted(get_open_reqs()["TEAM"].unique().tolist())


def get_locations():
    df = get_open_reqs()
    locs = set()
    for loc in df["LOCATION"]:
        if loc and loc.strip() and loc.strip().lower() != "remote":
            locs.add(loc.strip())
    return sorted(locs)
