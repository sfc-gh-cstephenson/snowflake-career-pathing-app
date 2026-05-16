# Plan: PDC Guidance Updates for Career Pathing App

## Summary of Changes (from Google Doc)

The PDC guidance requires 5 changes to reduce privacy risk and avoid the perception of automated decision-making:

## Changes

### 1. Privacy Notice on Resume Upload Page (`pages/2_resume.py`)
Add this text **above** the file uploader:

> "By uploading my resume, I understand Snowflake will process my personal information in accordance with its [Privacy Notice](https://www.snowflake.com/en/legal/privacy/privacy-policy/)."

### 2. Rename "Must Interview" Tier (`data/matching.py` + `pages/3_results.py`)
The "Must Interview" label implies candidates will automatically advance to interviews. Rename to **"Strong Match"** across:
- `TIER_THRESHOLDS` dict key
- `get_match_tier()` function
- `TIER_META` dict key and description
- The metric card on results page (`col4.metric`)

### 3. Remove Match % and Tier from All Roles Table (`pages/3_results.py`)
Remove `MATCH_SCORE` and `TIER` columns from the `st.dataframe()` call in the "All roles" section (lines 100-114).

### 4. Add "Not Limited to Top 5" Text (`pages/3_results.py`)
After the "Top 5 role matches" subheader, add text like:

> "These are your top 5 role matches based on your quiz and resume. You are not limited to these roles — explore all open positions and apply to any role at [careers.snowflake.com](https://careers.snowflake.com)."

### 5. Add Informational-Purposes Disclaimer (`pages/3_results.py`)
Add a disclaimer near the top of the results page:

> "The keyword identification and match percentage calculations shown here are for informational purposes only and do not reflect how Snowflake evaluates job applications submitted through careers.snowflake.com."

### 6. Test Locally
Start the app with `streamlit run` and verify all changes in the browser.

## Files Modified
- `pages/2_resume.py` — Privacy notice
- `data/matching.py` — Tier rename
- `pages/3_results.py` — Tier rename, remove columns, add disclaimers
