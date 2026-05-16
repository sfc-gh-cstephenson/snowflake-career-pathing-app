import streamlit as st
from data.matching import extract_keywords_from_text


st.title(":material/upload_file: Upload Your Resume")
st.write("Upload your resume to improve your match results. This step is **completely optional** and never required.")
st.caption("Career gaps, non-traditional paths, and varied experiences are strengths \u2014 not gaps to explain. We match on skills and interests, not timeline.")

st.markdown(
    'By uploading my resume, I understand Snowflake will process my personal '
    'information in accordance with its [Privacy Notice]'
    '(https://www.snowflake.com/en/legal/privacy/privacy-policy/).'
)

uploaded_file = st.file_uploader(
    "Resume file",
    type=["pdf", "txt", "md"],
    label_visibility="collapsed",
)

if uploaded_file is not None:
    raw = ""
    if uploaded_file.name.lower().endswith(".pdf"):
        from PyPDF2 import PdfReader
        import io
        reader = PdfReader(io.BytesIO(uploaded_file.read()))
        raw = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        raw = uploaded_file.read().decode("utf-8", errors="ignore")

    if raw.strip():
        keywords = extract_keywords_from_text(raw)
        st.session_state.resume_keywords = keywords

        st.success(f"Extracted **{len(keywords)}** keywords from your resume.")

        with st.expander("Preview extracted keywords"):
            st.write(", ".join(sorted(keywords)[:60]))

        st.caption("These keywords will be matched against role descriptions and required skills.")
    else:
        st.error("Could not extract any text from the uploaded file. Please try a different format.")

st.divider()

if not st.session_state.get("quiz_complete"):
    st.info("Complete the **Career Quiz** first for best results.")
else:
    if st.button("See My Matches", type="primary", use_container_width=True):
        st.switch_page("pages/3_results.py")
