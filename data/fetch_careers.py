import json
import re
import ssl
import urllib.request

def _build_ssl_context():
    ctx = ssl.create_default_context()
    try:
        ctx.load_default_certs()
    except Exception:
        pass
    return ctx

def _unverified_ssl_context():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx

def fetch_jobs():
    url = "https://api.ashbyhq.com/posting-api/job-board/snowflake"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for ctx in [_build_ssl_context(), _unverified_ssl_context()]:
        try:
            with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data.get("jobs", [])
        except Exception:
            continue
    raise RuntimeError("Could not fetch jobs from Ashby API")

def strip_html(html):
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_skills_from_desc(desc_text):
    known_skills = [
        "Python", "Java", "C++", "Go", "Rust", "TypeScript", "JavaScript",
        "React", "SQL", "Kubernetes", "AWS", "Azure", "GCP", "Docker",
        "Terraform", "Kafka", "Spark", "Airflow", "dbt", "Snowflake",
        "PyTorch", "TensorFlow", "Machine Learning", "NLP", "LLM",
        "REST API", "GraphQL", "Git", "Linux", "Scala", "Ruby",
        "Node.js", "CSS", "HTML", "Tableau", "Power BI", "Excel",
        "Statistics", "A/B Testing", "Data Modeling", "ETL",
        "Distributed Systems", "Microservices", "CI/CD",
    ]
    found = []
    desc_lower = desc_text.lower()
    for skill in known_skills:
        if skill.lower() in desc_lower:
            found.append(skill)
    return found

DEPT_TO_CATEGORY = {
    "Engineering": "Engineering",
    "Product": "Product",
    "Sales": "Sales",
    "Sales Development": "Sales",
    "Solution Engineering": "Solutions Engineering",
    "Marketing": "Marketing",
    "Finance and Accounting": "Finance",
    "People": "People & HR",
    "Legal": "Legal",
    "Data, Analytics and AI": "Data Science",
    "Global Support": "Support",
    "Professional Services": "Professional Services",
    "Enterprise Technology": "Enterprise Technology",
    "Revenue Operations": "Revenue Operations",
    "Alliances and Channels": "Partnerships",
    "Educational Services": "Education",
    "Workplace": "Workplace",
}

INTEREST_KEYWORDS = {
    "Engineering": "infrastructure, scalability, backend, systems, cloud",
    "Product": "product strategy, roadmap, user experience, design",
    "Sales": "customer success, revenue, business development, enterprise",
    "Solutions Engineering": "consulting, architecture, demos, customer facing",
    "Marketing": "content, brand, growth, campaigns, analytics",
    "Finance": "finance, accounting, planning, compliance",
    "People & HR": "people, culture, talent, DEI, workforce",
    "Data Science": "analytics, machine learning, AI, data, statistics",
    "Support": "customer support, troubleshooting, technical support",
    "Professional Services": "consulting, implementation, customer success",
    "Enterprise Technology": "IT, enterprise systems, automation",
    "Revenue Operations": "operations, analytics, process, forecasting",
    "Partnerships": "partnerships, alliances, channels, ecosystem",
    "Education": "training, education, enablement, curriculum",
    "Legal": "legal, compliance, contracts, governance",
    "Workplace": "facilities, workplace, office, operations",
}

def infer_level(title):
    t = title.lower()
    if "intern" in t or "entry" in t:
        return "Entry"
    if "staff" in t or "principal" in t or "distinguished" in t:
        return "Staff"
    if any(kw in t for kw in ["senior", "sr.", "lead", "manager", "director", "head of", "vp"]):
        return "Senior"
    return "Mid"

def process_jobs(jobs):
    rows = []
    seen_titles = set()
    for job in jobs:
        if not job.get("isListed"):
            continue
        title = job.get("title", "").strip()
        if not title or title in seen_titles:
            continue
        seen_titles.add(title)

        dept = job.get("department", "Other")
        team = job.get("team", dept)
        location = job.get("location", "Remote")
        is_remote = job.get("isRemote") or False

        desc_html = job.get("descriptionHtml", "")
        desc_text = strip_html(desc_html)
        short_desc = desc_text[:300].rsplit(" ", 1)[0] + "..." if len(desc_text) > 300 else desc_text

        skills = extract_skills_from_desc(desc_text)
        category = DEPT_TO_CATEGORY.get(dept, "Other")
        level = infer_level(title)
        interest_tags = INTEREST_KEYWORDS.get(category, "general")

        rows.append({
            "REQ_ID": job.get("id", "")[:12],
            "TITLE": title,
            "TEAM": team,
            "DEPARTMENT": dept,
            "LEVEL": level,
            "LOCATION": location,
            "REMOTE": is_remote,
            "SKILLS": ", ".join(skills) if skills else "General",
            "DESCRIPTION": short_desc,
            "CATEGORY": category,
            "INTEREST_TAGS": interest_tags,
            "APPLY_URL": job.get("applyUrl", ""),
        })
    return rows
