import gradio as gr
import re

SKILLS_DB = [
    "python","javascript","typescript","java","c++","c#","go","rust",
    "react","vue","angular","next.js","node.js","django","flask","fastapi",
    "machine learning","deep learning","nlp","computer vision",
    "tensorflow","pytorch","keras","scikit-learn",
    "sql","postgresql","mysql","mongodb","redis","firebase",
    "aws","azure","gcp","docker","kubernetes","git","linux","terraform",
    "data analysis","power bi","tableau","excel","pandas","numpy",
    "automation","api","rest","graphql","agile","scrum"
]

JOB_ROLES = [
    (["machine learning","deep learning","pytorch","tensorflow"], "🤖 AI / ML Engineer"),
    (["react","vue","angular","next.js"], "🎨 Frontend Developer"),
    (["node.js","django","flask","fastapi"], "⚙️ Backend Developer"),
    (["aws","azure","docker","kubernetes"], "☁️ DevOps Engineer"),
    (["sql","data analysis","pandas","tableau"], "📊 Data Analyst"),
    (["python","automation"], "🐍 Python Developer"),
]

def extract_skills(text):
    lower = text.lower()
    return [s for s in SKILLS_DB if s in lower]

def suggest_job(text):
    lower = text.lower()
    for keywords, role in JOB_ROLES:
        if any(k in lower for k in keywords):
            return role
    return "💼 Software Engineer"

def score_resume(text, skills):
    score = min(len(skills) * 5, 40)
    words = len(text.split())
    if words > 100: score += 10
    if words > 200: score += 10
    if re.search(r'experience|developed|built|led|managed', text, re.I): score += 15
    if re.search(r'\b\d{4}\b', text): score += 10
    if re.search(r'github|linkedin|portfolio', text, re.I): score += 10
    if re.search(r'bachelor|master|degree|university', text, re.I): score += 5
    return min(score, 100)

def generate_tips(text, skills, score):
    tips = []
    if len(skills) < 5: tips.append("🛠️ Add more technical skills — aim for 8-10+")
    if len(text.split()) < 150: tips.append("📝 Resume too short — add more detail about projects/experience")
    if not re.search(r'github|linkedin', text, re.I): tips.append("🔗 Add GitHub and LinkedIn profile links")
    if not re.search(r'\d+%|\d+ years', text, re.I): tips.append("📈 Add numbers — e.g. 'improved speed by 30%'")
    if not re.search(r'project|built|developed', text, re.I): tips.append("🚀 Mention specific projects you built")
    if not tips: tips.append("✅ Great resume! Keep it updated.")
    return "\n".join(tips)

def match_jd(resume, jd):
    if not jd.strip():
        return "No job description provided."
    resume_lower = resume.lower()
    words = re.findall(r'\b[a-z]{4,}\b', jd.lower())
    stop = {"with","that","this","from","have","will","your","they","their","about"}
    unique = list(set(w for w in words if w not in stop))
    matched = [w for w in unique if w in resume_lower]
    missing = [w for w in unique if w not in resume_lower][:8]
    percent = round(len(matched)/len(unique)*100) if unique else 0
    result = f"Match Score: {percent}%\n"
    if percent >= 70: result += "✅ Strong match!\n"
    elif percent >= 40: result += "⚠️ Decent match — add missing keywords\n"
    else: result += "❌ Low match — tailor your resume\n"
    if missing:
        result += f"\nMissing Keywords:\n{', '.join(missing)}"
    return result

def analyze_resume(resume_text, jd_text):
    if not resume_text.strip():
        return "Please paste your resume.", "", "", "0/100", "", ""

    skills = extract_skills(resume_text)
    job = suggest_job(resume_text)
    score = score_resume(resume_text, skills)
    sentences = re.split(r'(?<=[.!?]) +', resume_text)
    important = [s for s in sentences if re.search(r'experience|developed|built|engineer|skills|worked|created', s, re.I)]
    summary = " ".join((important or sentences)[:3])
    tips = generate_tips(resume_text, skills, score)
    jd_result = match_jd(resume_text, jd_text)
    skills_text = ", ".join(skills) if skills else "No skills detected"
    score_text = f"{score}/100"

    return summary, skills_text, job, score_text, tips, jd_result

with gr.Blocks(title="🚀 AI Resume Analyzer", theme=gr.themes.Soft()) as app:
    gr.Markdown("""
    # 🚀 AI Resume Analyzer
    ### Professional Edition — Skills · Score · Job Match · Tips · JD Match
    """)

    with gr.Row():
        with gr.Column():
            resume_input = gr.Textbox(
                lines=12,
                placeholder="Paste your resume text here...",
                label="📄 Your Resume"
            )
            jd_input = gr.Textbox(
                lines=5,
                placeholder="Paste job description here (optional)...",
                label="🎯 Job Description (Optional)"
            )
            analyze_btn = gr.Button("🚀 Analyze Resume", variant="primary", size="lg")

        with gr.Column():
            summary_out = gr.Textbox(label="🧠 AI Summary")
            skills_out = gr.Textbox(label="💡 Skills Detected")
            job_out = gr.Textbox(label="💼 Suggested Job Role")
            score_out = gr.Textbox(label="⭐ Resume Score")
            tips_out = gr.Textbox(label="💬 Improvement Tips", lines=5)
            jd_out = gr.Textbox(label="🎯 JD Match Result", lines=5)

    analyze_btn.click(
        fn=analyze_resume,
        inputs=[resume_input, jd_input],
        outputs=[summary_out, skills_out, job_out, score_out, tips_out, jd_out]
    )

app.launch()