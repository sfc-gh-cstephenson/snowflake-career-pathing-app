# Snowflake Career Pathing Quiz

An interactive Streamlit app that matches prospective talent to open Snowflake roles based on a career quiz and optional resume upload.

## Setup

```bash
pip install -r requirements.txt
```

## Run locally

```bash
cd streamlit-app
streamlit run streamlit_app.py
```

## Pages

| Page | Description |
|---|---|
| Career Quiz | Guided quiz: experience level, interests, skills, work style |
| Upload Resume | Upload a plain-text resume to boost match accuracy |
| Your Matches | Ranked role matches with score breakdowns and charts |

## Swapping in real data

Replace `data/mock_reqs.py` with a module that queries `CAREER_PATHING_DB.PUBLIC.OPEN_REQS` via Snowpark:

```python
from snowflake.snowpark.context import get_active_session
import streamlit as st

@st.cache_data(ttl=600)
def get_open_reqs():
    session = get_active_session()
    return session.table("CAREER_PATHING_DB.PUBLIC.OPEN_REQS").to_pandas()
```

## Deploy to Snowflake (SiS)

1. Upload files to a Snowflake stage
2. Create a STREAMLIT object pointing to the stage
3. Set the query warehouse

See the Snowflake docs for full deployment instructions.
