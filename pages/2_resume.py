import streamlit as st
from data.matching import extract_keywords_from_text


st.title(":material/upload_file: Upload Your Resume")
st.write("Want even better matches? Upload your resume so we can tailor results to your experience. This step is completely optional, but highly recommended.")
st.caption("We value skills, interests, and potential\u2014not just job titles or timelines.")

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

        st.success(f"We found **{len(keywords)}** relevant skills and keywords from your resume.")

        with st.expander("Preview extracted keywords"):
            st.write(", ".join(sorted(keywords)[:60]))

        st.caption("These recommendations match your experience with role requirements and team needs.")
    else:
        st.error("We couldn't read text from that file. Try uploading a different format or version.")

st.divider()

if not st.session_state.get("quiz_complete"):
    st.info("Complete the quiz on the previous page to get the best match results.")
else:
    if st.button("See My Matches", type="primary", use_container_width=True):
        st.switch_page("pages/3_results.py")
