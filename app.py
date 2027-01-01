import os
import time
import streamlit as st
from pypdf import PdfReader
from fpdf import FPDF
from google import genai
from dotenv import load_dotenv

load_dotenv()

# --- WORKFLOW FUNCTION 1: EXTRACT TEXT FROM PDF ---
def extract_text_from_pdf(uploaded_file) -> str:
    """Reads an uploaded PDF file and extracts all text."""
    reader = PdfReader(uploaded_file)
    extracted_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            extracted_text.append(text)
    return "\n".join(extracted_text).strip()

# --- WORKFLOW FUNCTION 2: ANALYZE WITH GEMINI AI ---
def analyze_resume_with_gemini(resume_text: str, job_description: str, api_key: str) -> str:
    """Sends extracted resume text and job description to Gemini with automatic retry & fallback."""
    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an expert Technical Recruiter and Applicant Tracking System (ATS) specialist.
    Analyze the following Resume against the provided Job Description.

    Provide your evaluation in clean Markdown using these exact sections:
    ### 1. ATS Match Score
    - Give a clear percentage score (e.g., **78%**) and a 2-sentence summary explaining why.

    ### 2. Missing Keywords & Skills
    - Bullet list of critical technical skills, tools, or keywords present in the Job Description but missing from the Resume.

    ### 3. Key Strengths
    - Bullet list of areas where the candidate aligns well with the role.

    ### 4. Actionable Improvements
    - Specific bullet-point suggestions on how to rewrite experience bullets, add metrics, or restructure sections to pass ATS filters.

    ---
    **JOB DESCRIPTION:**
    {job_description}

    ---
    **RESUME TEXT:**
    {resume_text}
    """

    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite"]
    last_error = None

    for model_name in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                return response.text
            except Exception as e:
                last_error = e
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(2)
                    continue
                elif "404" in str(e) or "NOT_FOUND" in str(e):
                    break
                else:
                    raise e

    raise RuntimeError(f"All Gemini models are currently busy. Please try again in a minute. Details: {last_error}")

# --- WORKFLOW FUNCTION 3: CONVERT REPORT TO PDF ---
def create_pdf_report(report_text: str) -> bytes:
    """Converts the Markdown report text into a clean downloadable PDF."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(pdf.epw, 10, "AI Resume ATS Analysis Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    # Clean basic Markdown symbols and unsupported Unicode characters
    clean_text = report_text.replace("**", "").replace("### ", "").replace("## ", "")
    clean_text = clean_text.encode("latin-1", "replace").decode("latin-1")

    pdf.set_font("Helvetica", size=11)
    for line in clean_text.split("\n"):
        stripped = line.strip()
        pdf.set_x(pdf.l_margin)  # Always reset cursor to left margin

        if not stripped:
            pdf.ln(4)  # Handle blank lines cleanly without calling multi_cell
        elif stripped.startswith(("1.", "2.", "3.", "4.")):
            pdf.ln(3)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("Helvetica", "B", 12)
            pdf.multi_cell(pdf.epw, 7, stripped)
            pdf.set_font("Helvetica", size=11)
        else:
            pdf.multi_cell(pdf.epw, 6, stripped)

    return bytes(pdf.output())


# --- WORKFLOW FUNCTION 4: MAIN PIPELINE & UI ---
def run_resume_analyzer_workflow():
    st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

    st.title("📄 AI Resume Analyzer")
    st.markdown("Upload your PDF resume and paste a job description to run the Gemini AI analysis workflow.")

    api_key = os.getenv("GEMINI_API_KEY")

    # Initialize session state so the report persists when clicking download buttons
    if "analysis_report" not in st.session_state:
        st.session_state.analysis_report = None

    col1, col2 = st.columns(2)
    with col1:
        uploaded_pdf = st.file_uploader("1. Upload Your Resume (PDF)", type=["pdf"])
    with col2:
        job_description = st.text_area(
            "2. Paste Target Job Description",
            height=220,
            placeholder="Paste the job requirements, skills, and responsibilities here..."
        )

    if st.button("🚀 Run Analysis Workflow", type="primary", use_container_width=True):
        if not api_key:
            st.error("Missing GEMINI_API_KEY! Please add it to your .env file.")
            return
        if not uploaded_pdf:
            st.warning("Please upload a PDF resume first.")
            return
        if not job_description.strip():
            st.warning("Please paste a job description to compare against.")
            return

        try:
            with st.status("Running AI Resume Workflow...", expanded=True) as status:
                st.write("📄 Extracting text from uploaded PDF...")
                resume_text = extract_text_from_pdf(uploaded_pdf)

                if not resume_text:
                    status.update(label="Extraction Failed", state="error")
                    st.error("No readable text found in this PDF. Make sure it isn't a scanned image.")
                    return

                st.write("🤖 Analyzing resume against job description with Gemini AI...")
                st.session_state.analysis_report = analyze_resume_with_gemini(resume_text, job_description, api_key)
                status.update(label="Workflow Complete!", state="complete")

        except Exception as e:
            st.error(f"Workflow Error: {e}")

    # Display Report & Download Buttons whenever a report exists in session_state
    if st.session_state.analysis_report:
        st.divider()
        st.subheader("📊 ATS Analysis Report")
        st.markdown(st.session_state.analysis_report)

        st.divider()
        dl_col1, dl_col2 = st.columns(2)

        with dl_col1:
            st.download_button(
                label="⬇️ Download Report as Markdown (.md)",
                data=st.session_state.analysis_report,
                file_name="ATS_Resume_Report.md",
                mime="text/markdown",
                use_container_width=True
            )

        with dl_col2:
            pdf_bytes = create_pdf_report(st.session_state.analysis_report)
            st.download_button(
                label="⬇️ Download Report as PDF (.pdf)",
                data=pdf_bytes,
                file_name="ATS_Resume_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

if __name__ == "__main__":
    run_resume_analyzer_workflow()
