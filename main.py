from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from pathlib import Path
import hashlib, uuid

app = FastAPI(title="GRAMFIN AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
DATA = Path("uploads")
DATA.mkdir(exist_ok=True)
ALLOWED = {".pdf", ".png", ".jpg", ".jpeg", ".csv", ".txt"}

class Borrower(BaseModel):
    name: str
    activity: str
    village: str | None = None

@app.get("/health")
def health():
    return {"status":"ok","service":"GRAMFIN AI API","mode":"prototype"}

@app.post("/borrowers")
def create_borrower(item: Borrower):
    return {"id":f"BR-{uuid.uuid4().hex[:8].upper()}","name":item.name,"activity":item.activity,"village":item.village,"status":"Needs review"}

@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(415, "Supported formats: PDF, JPG, PNG, CSV, TXT")
    content = await file.read()
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(413, "File exceeds 15 MB prototype limit")
    digest = hashlib.sha256(content).hexdigest()
    stored = DATA / f"{uuid.uuid4().hex}{suffix}"
    stored.write_bytes(content)
    return {"document_id":stored.stem,"filename":file.filename,"bytes":len(content),"sha256":digest,
            "status":"stored_for_processing","note":"OCR and AI extraction are not enabled in this starter backend."}

@app.get("/demo/transactions")
def demo_transactions():
    return {"currency":"INR","synthetic":True,"transactions":[
      {"date":"2026-12-02","description":"Dairy cooperative payment","amount":8500,"classification":"potential_business_income"},
      {"date":"2026-12-05","description":"UPI transfer received","amount":2000,"classification":"unclassified"},
      {"date":"2026-12-08","description":"Farm supply purchase","amount":-3200,"classification":"potential_operating_expense"},
      {"date":"2026-12-12","description":"Government benefit transfer","amount":1500,"classification":"possible_subsidy"}]}
