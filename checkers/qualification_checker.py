"""
qualification_checker.py
--------------------------
Cross-checks the doctor's claimed qualification:
- Is the medical college/university one that NMC recognizes (demo subset)?
- If the doctor claims to be a Foreign Medical Graduate (FMG), have they
  cleared FMGE (Foreign Medical Graduate Examination)? This is mandatory
  by law for FMGs to legally practice in India.

Max score: 20 points
"""

from mock_data import RECOGNIZED_COLLEGES


def check_qualification(university: str, is_foreign_graduate: bool, fmge_cleared: bool) -> dict:
    if not university or not university.strip():
        return {
            "score": 0,
            "max_score": 20,
            "reason": "No university/college provided.",
        }

    uni_norm = university.strip().lower()

    if is_foreign_graduate:
        if fmge_cleared:
            return {
                "score": 20,
                "max_score": 20,
                "reason": "Foreign Medical Graduate with FMGE cleared — eligible to practice.",
            }
        return {
            "score": 0,
            "max_score": 20,
            "reason": "Foreign Medical Graduate WITHOUT FMGE clearance — NOT legally eligible to practice in India. High fraud risk.",
        }

    if uni_norm in RECOGNIZED_COLLEGES:
        return {
            "score": 20,
            "max_score": 20,
            "reason": f"'{university}' is an NMC-recognized institution (demo list).",
        }

    return {
        "score": 10,
        "max_score": 20,
        "reason": f"'{university}' not found in recognized-institution demo list — needs manual verification.",
    }
