from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uuid
import random


app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# IN-MEMORY DATABASE
# -----------------------------
applications = {}

# -----------------------------
# MODELS
# -----------------------------
class FieldIssue(BaseModel):
    field: str
    issue: str

class Application(BaseModel):
    id: str
    extracted_data: dict
    issues: List[FieldIssue]
    risk: str
    status: str
    history: List[str]

# -----------------------------
# MOCK AI EXTRACTION
# -----------------------------

def extract_document(data: bytes):
    sample_names = [
        "John Doe",
        "Jane Smith",
        "Robert Kumar",
        "Mary Wilson"
    ]

    return {
        "name": random.choice(sample_names),
        "age": random.randint(18,65),
        "income": random.randint(25000,150000),
        "policy_amount": random.randint(500000,5000000)
    }

# -----------------------------
# RULE ENGINE
# -----------------------------
def validate_rules(data):
    issues = []

    if data["age"] < 18:
        issues.append({"field": "age", "issue": "Applicant must be 18+"})

    if data["income"] < 30000:
        issues.append({"field": "income", "issue": "Income too low"})

    if data["policy_amount"] > data["income"] * 20:
        issues.append({"field": "policy_amount", "issue": "Policy too high for income"})

    return issues

# -----------------------------
# RISK CLASSIFICATION
# -----------------------------
def classify_risk(issues):
    if len(issues) == 0:
        return "LOW"
    elif len(issues) <= 2:
        return "MEDIUM"
    else:
        return "HIGH"

# -----------------------------
# SUMMARY GENERATION
# -----------------------------
def generate_summary(data, issues):
    summary = f"Applicant {data['name']} aged {data['age']} applied.\n"

    if issues:
        summary += "Issues found:\n"
        for i in issues:
            summary += f"- {i['field']}: {i['issue']}\n"
    else:
        summary += "No issues found."

    return summary

# -----------------------------
# API: Upload Document
# -----------------------------
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()

    extracted = extract_document(content)
    issues = validate_rules(extracted)
    risk = classify_risk(issues)

    app_id = str(uuid.uuid4())

    new_app = {
        "id": app_id,
        "extracted_data": extracted,
        "issues": issues,
        "risk": risk,
        "status": "PENDING_FIX",
        "history": ["Application uploaded"]
    }

    applications[app_id] = new_app

    return {
        "application_id": app_id,
        "data": extracted,
        "issues": issues,
        "risk": risk,
        "summary": generate_summary(extracted, issues)
    }

# -----------------------------
# API: Data
# -----------------------------
@app.post("/fix/{app_id}")
def fix(app_id: str, new_data: dict):
    app_data = applications.get(app_id)

    if not app_data:
        return {"error": "Application not found"}

    app_data["extracted_data"].update(new_data)
    issues = validate_rules(app_data["extracted_data"])
    risk = classify_risk(issues)

    app_data["issues"] = issues
    app_data["risk"] = risk

    if not issues:
        app_data["status"] = "UNDER_REVIEW"

    app_data["history"].append("Applicant corrected data")

    return {
        "data": app_data["extracted_data"],
        "issues": issues,
        "risk": risk
    }

# -----------------------------
# REVIEWER ACTIONS
# -----------------------------
@app.post("/review/{app_id}")
def review(app_id: str, action: str):
    app_data = applications.get(app_id)

    if not app_data:
        return {"error": "Application not found"}

    if action == "accept":
        app_data["status"] = "APPROVED"
        app_data["history"].append("Reviewer approved")

    elif action == "reject":
        app_data["status"] = "REJECTED"
        app_data["history"].append("Reviewer rejected")

    elif action == "escalate":
        app_data["status"] = "ESCALATED"
        app_data["history"].append("Reviewer escalated")

    return {"status": app_data["status"]}

# -----------------------------
# SENIOR REVIEW
# -----------------------------
@app.post("/senior_review/{app_id}")
def senior_review(app_id: str, decision: str):
    app_data = applications.get(app_id)

    if not app_data:
        return {"error": "Application not found"}

    if decision == "approve":
        app_data["status"] = "FINAL_APPROVED"
        app_data["history"].append("Senior approved")

    elif decision == "reject":
        app_data["status"] = "FINAL_REJECTED"
        app_data["history"].append("Senior rejected")

    return {"status": app_data["status"]}

# -----------------------------
# GET HISTORY
# -----------------------------
@app.get("/history/{app_id}")
def history(app_id: str):
    return applications.get(app_id)