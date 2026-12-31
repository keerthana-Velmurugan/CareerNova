"""AI Resume Analyzer - Flask backend."""
import os
import re
from flask import Flask, render_template, request, flash
from werkzeug.utils import secure_filename

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document
except ImportError:
    Document = None

ROOT = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(ROOT, "uploads")
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

app = Flask(__name__)
app.config["SECRET_KEY"] = "local-development-key-change-before-deployment"
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
os.makedirs(UPLOAD_DIR, exist_ok=True)

SKILLS = [
    "python", "java", "javascript", "c", "c++", "c#", "html", "css",
    "react", "node.js", "flask", "django", "mysql", "postgresql",
    "mongodb", "sql", "machine learning", "deep learning", "data analysis",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "opencv",
    "nlp", "power bi", "tableau", "excel", "git", "github", "docker",
    "aws", "azure", "linux", "rest api", "data structures", "algorithms",
    "cybersecurity", "communication", "leadership", "problem solving"
]
STOP_WORDS = {
    "the", "and", "for", "with", "you", "your", "are", "our", "will", "this",
    "that", "from", "have", "has", "had", "was", "were", "into", "their",
    "they", "them", "who", "what", "when", "where", "how", "can", "could",
    "should", "would", "using", "use", "used", "work", "working", "role",
    "job", "candidate", "experience", "years", "year", "skills", "skill",
    "knowledge", "strong", "good", "required", "responsibilities", "degree",
    "team", "including", "such", "other", "more", "least"
}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def read_resume(path, extension):
    if extension == "txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as handle:
            return handle.read()
    if extension == "pdf":
        if PdfReader is None:
            raise RuntimeError("PDF package is missing. Run run.bat again.")
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if extension == "docx":
        if Document is None:
            raise RuntimeError("DOCX package is missing. Run run.bat again.")
        doc = Document(path)
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(lines)
    raise ValueError("Unsupported file format.")

def words(text):
    return set(re.findall(r"[a-zA-Z][a-zA-Z0-9+#.]{1,}", text.lower()))

def analyze(resume_text, job_text):
    job_words = {w for w in words(job_text) if w not in STOP_WORDS and len(w) > 2}
    resume_words = words(resume_text)
    matched = sorted(w for w in job_words if w in resume_words)
    missing = sorted(job_words - set(matched))
    score = round(100 * len(matched) / len(job_words)) if job_words else 0
    lower = resume_text.lower()
    job_lower = job_text.lower()
    detected_skills = [s for s in SKILLS if s in lower]
    job_skills = [s for s in SKILLS if s in job_lower]
    sections = {
        "Email": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text)),
        "Phone": bool(re.search(r"\+?\d[\d\s().-]{7,}\d", resume_text)),
        "Education": any(x in lower for x in ("education", "university", "college", "bachelor", "degree")),
        "Experience": any(x in lower for x in ("experience", "employment", "internship", "worked")),
        "Projects": "project" in lower,
        "Skills": "skill" in lower or bool(detected_skills),
    }
    tips = []
    for section, message in [
        ("Email", "Add a professional email address near the top."),
        ("Phone", "Add a reachable phone number."),
        ("Education", "Add your education, institution and graduation details."),
        ("Projects", "Add relevant projects and describe your contribution."),
        ("Skills", "Add a clearly labelled skills section with skills you can demonstrate."),
    ]:
        if not sections[section]:
            tips.append(message)
    missing_skills = [s for s in job_skills if s not in detected_skills]
    if missing_skills:
        tips.append("If accurate, include relevant skills from the job description: " + ", ".join(missing_skills[:10]) + ".")
    tips.append("Use measurable outcomes in project and experience descriptions where possible.")
    return {
        "score": score, "matched": matched[:35], "missing": missing[:35],
        "detected_skills": detected_skills, "missing_skills": missing_skills,
        "sections": sections, "tips": tips, "word_count": len(resume_text.split())
    }

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        upload = request.files.get("resume")
        job_text = request.form.get("job_description", "").strip()
        if upload is None or not upload.filename:
            flash("Choose a resume file before analyzing.", "error")
        elif not allowed_file(upload.filename):
            flash("Upload a PDF, DOCX or TXT file only.", "error")
        elif not job_text:
            flash("Paste the job description before analyzing.", "error")
        else:
            safe_name = secure_filename(upload.filename)
            ext = safe_name.rsplit(".", 1)[1].lower()
            saved = os.path.join(UPLOAD_DIR, "current_resume." + ext)
            try:
                upload.save(saved)
                resume_text = read_resume(saved, ext)
                if len(resume_text.strip()) < 30:
                    flash("Not enough readable text was found. Scanned PDFs need OCR; try a text-based PDF, DOCX or TXT.", "error")
                else:
                    result = analyze(resume_text, job_text)
            except Exception as exc:
                flash("Unable to read this resume: " + str(exc), "error")
    return render_template("index.html", result=result)

@app.errorhandler(413)
def file_too_large(_error):
    flash("File is too large. Maximum size is 5 MB.", "error")
    return render_template("index.html"), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
