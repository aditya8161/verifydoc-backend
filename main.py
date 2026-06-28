"""
main.py
--------
VerifyDoc — A Doctor Verification Layer for Telemedicine Platforms (Practo MVP)

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000

Then open frontend/index.html in your browser (or deploy separately).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import asyncio

from checkers.nmc_checker import check_nmc_registration
from checkers.state_council_checker import check_state_council
from checkers.qualification_checker import check_qualification
from checkers.keyword_checker import check_keywords
from scoring import score_doctor
from mock_data import DOCTOR_DB

app = FastAPI(
    title="VerifyDoc API",
    description="Doctor registration verification layer for telemedicine platforms (NMC-based)",
    version="1.0.0",
)

# CORS enabled for all origins so the frontend (hosted separately, e.g. on
# Vercel/Netlify) can call this API regardless of where it's deployed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DoctorVerifyRequest(BaseModel):
    full_name: str = Field(..., description="Doctor's full name as it appears on their profile")
    nmc_reg_number: str = Field(..., description="NMC / State Council registration number")
    state_council_code: Optional[str] = Field("", description="e.g. MMC, DMC, KMC")
    university: Optional[str] = Field("", description="Medical college / university name")
    is_foreign_graduate: Optional[bool] = Field(False)
    fmge_cleared: Optional[bool] = Field(False)
    bio_or_clinic_description: Optional[str] = Field("", description="Profile bio / clinic description text")


@app.get("/")
def root():
    return {
        "service": "VerifyDoc API",
        "status": "running",
        "docs": "/docs",
        "endpoints": ["/verify", "/sample-doctors", "/health"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/sample-doctors")
def sample_doctors():
    """Returns demo doctor records (mix of genuine + fraudulent) so the
    frontend can offer 'Try a sample' buttons for instant demoing."""
    samples = []
    for doc in DOCTOR_DB:
        samples.append({
            "full_name": doc["name"],
            "nmc_reg_number": doc["reg_number"],
            "state_council_code": doc["state_council_code"],
            "university": doc["university"],
            "is_foreign_graduate": doc["is_foreign_graduate"],
            "fmge_cleared": doc["is_foreign_graduate"],  # demo data: foreign grads here are FMGE-cleared
            "bio_or_clinic_description": "",
        })
    # Add a couple of obviously fake doctors for the "suspicious" demo path
    samples.append({
        "full_name": "Dr. Fake Kumar",
        "nmc_reg_number": "00000",
        "state_council_code": "XYZ",
        "university": "Self-Taught Medical Institute",
        "is_foreign_graduate": False,
        "fmge_cleared": False,
        "bio_or_clinic_description": "100% cure guaranteed for all diseases, no degree required, instant recovery!",
    })
    samples.append({
        "full_name": "Dr. Imposter Singh",
        "nmc_reg_number": "12345",  # valid number but WRONG name → triggers mismatch
        "state_council_code": "MMC",
        "university": "Grant Medical College, Mumbai",
        "is_foreign_graduate": False,
        "fmge_cleared": False,
        "bio_or_clinic_description": "",
    })
    return {"samples": samples}


@app.post("/verify")
async def verify_doctor(request: DoctorVerifyRequest):
    # Run NMC check (async, may call live API) concurrently with the
    # synchronous local checks for best performance.
    nmc_task = asyncio.create_task(
        check_nmc_registration(request.full_name, request.nmc_reg_number)
    )

    council_result = check_state_council(request.state_council_code or "")
    qual_result = check_qualification(
        request.university or "", request.is_foreign_graduate, request.fmge_cleared
    )
    keyword_result = check_keywords(request.bio_or_clinic_description or "")

    nmc_result = await nmc_task

    result = score_doctor(nmc_result, council_result, qual_result, keyword_result)

    return {
        "doctor_name": request.full_name,
        "nmc_reg_number": request.nmc_reg_number,
        "result": result,
    }
