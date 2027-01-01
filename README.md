📄 AI Resume Analyzer (Gemini AI + Streamlit)

An interactive Applicant Tracking System (ATS) resume analyzer built with Python, Streamlit, and the Google Gemini API. Upload a PDF resume and paste any target job description to receive an instant ATS match score, missing keyword breakdown, key strengths, and actionable bullet-point improvements—complete with one-click Markdown and PDF report downloads.

✨ Features

• PDF Text Extraction: Parses multi-page PDF resumes cleanly using pypdf.
• AI-Powered ATS Evaluation: Uses Google's gemini-3.5-flash-lite (with automatic retry and fallback model support) to evaluate resumes against job descriptions.
• Structured Feedback: Breaks down results into ATS Match Score, Missing Keywords & Skills, Key Strengths, and Actionable Improvements.
• Exportable Reports: Download your generated ATS report as either a Markdown (.md) file or a formatted PDF (.pdf) document.
• Secure API Handling: Loads your Gemini API key silently from a local .env file without exposing credentials in the UI.

🛠️ Tech Stack

• Frontend / UI: Streamlit
• AI Engine: Google GenAI SDK (google-genai)
• PDF Parsing & Generation: pypdf, fpdf2
• Environment Management: python-dotenv

📂 Project Structure

Show Code
Download diagram SVG

🚀 Setup & Installation


1. Clone the Repository

bash
git clone https://github.com/your-username/ai-resume-analyzer.git
cd ai-resume-analyzer
Use code with caution.

2. Create & Activate a Virtual Environment

Windows (PowerShell):
powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
Use code with caution.
macOS / Linux:
bash
python3 -m venv .venv
source .venv/bin/activate
Use code with caution.

3. Install Dependencies

bash
pip install -r requirements.txt
Use code with caution.

4. Configure Your Gemini API Key

1. Get a free API key from Google AI Studio.
2. Create a .env file in the root directory and add your key:
env
GEMINI_API_KEY="your_actual_gemini_api_key_here"
Use code with caution.

5. Run the Application

bash
python -m streamlit run app.py
Use code with caution.
Open your browser to http://localhost:8501 to start analyzing resumes.

⚠️ Note on PDF Files

Ensure your uploaded resume is a text-based PDF rather than a scanned image so pypdf can extract the content accurately.