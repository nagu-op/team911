from flask import Flask, request, jsonify
from flask_cors import CORS
import pdfplumber
import re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer
from reportlab.platypus import ListFlowable
from reportlab.platypus import ListItem
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.platypus import Spacer
import os


app = Flask(__name__)
CORS(app)

# Hardcoded job keywords
JOB_KEYWORDS = {
    "frontend developer": [
        "react", "javascript", "html", "css", "redux",
        "git", "api", "responsive", "tailwind"
    ],
    "data analyst": [
        "python", "sql", "excel", "pandas",
        "power bi", "statistics", "visualization"
    ]
}

def extract_text(file):
    with pdfplumber.open(file) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def keyword_score(resume_text, job_role):
    resume_text = resume_text.lower()
    keywords = JOB_KEYWORDS.get(job_role.lower(), [])
    
    if not keywords:
        return 0, []

    matched = []
    for word in keywords:
        if word in resume_text:
            matched.append(word)

    score = (len(matched) / len(keywords)) * 100
    return score, matched

def structure_score(resume_text):
    sections = ["education", "experience", "skills", "projects"]
    resume_text = resume_text.lower()

    found = 0
    for section in sections:
        if section in resume_text:
            found += 1

    return (found / len(sections)) * 100

def has_numbers(text):
    return bool(re.search(r'\d', text))

@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files["resume"]
    job_role = request.form["job_role"]

    resume_text = extract_text(file)

    k_score, matched_keywords = keyword_score(resume_text, job_role)
    s_score = structure_score(resume_text)

    final_score = (0.6 * k_score) + (0.4 * s_score)

    suggestions = []

    if k_score < 50:
        suggestions.append("Add more relevant technical skills for this job role.")

    if not has_numbers(resume_text):
        suggestions.append("Add measurable achievements (e.g., improved performance by 30%).")

    if s_score < 75:
        suggestions.append("Ensure your resume contains Education, Experience, Skills, and Projects sections.")

    return jsonify({
        "final_score": round(final_score, 2),
        "keyword_score": round(k_score, 2),
        "structure_score": round(s_score, 2),
        "matched_keywords": matched_keywords,
        "suggestions": suggestions
    })

def generate_resume_content(role):
    role = role.lower()

    if "frontend" in role:
        skills = "React, JavaScript, HTML, CSS, Redux, Git"
        experience = "Developed responsive web applications using React and improved performance by 30%."
    elif "data" in role:
        skills = "Python, SQL, Pandas, Excel, Power BI"
        experience = "Analyzed datasets to extract insights and improved reporting efficiency by 25%."
    else:
        skills = "Communication, Teamwork, Problem Solving"
        experience = "Worked on multiple projects delivering measurable results."

    content = f"""
John Doe
Email: johndoe@email.com

EDUCATION
Bachelor of Computer Science

EXPERIENCE
{experience}

PROJECTS
Built multiple projects relevant to {role}.

SKILLS
{skills}
    """

    return content
@app.route("/generate-resume", methods=["POST"])
def generate_resume():
    data = request.json
    role = data["job_role"]

    content = generate_resume_content(role)

    file_path = "generated_resume.pdf"
    doc = SimpleDocTemplate(file_path)
    elements = []

    styles = getSampleStyleSheet()
    style = styles["Normal"]

    for line in content.split("\n"):
        elements.append(Paragraph(line, style))
        elements.append(Spacer(1, 0.2 * inch))

    doc.build(elements)

    return jsonify({
        "resume_text": content,
        "pdf_url": "http://127.0.0.1:5000/download-resume"
    })


if __name__ == "__main__":
    app.run(debug=True)
