"""
state_council_checker.py
-------------------------
Validates that the State Medical Council code provided is a real,
recognized council. Doctors registered in India must be registered with
a State Medical Council (in addition to being in the NMC central registry).

Max score: 20 points
"""

from mock_data import VALID_STATE_COUNCIL_CODES


def check_state_council(state_council_code: str) -> dict:
    if not state_council_code or not state_council_code.strip():
        return {
            "score": 0,
            "max_score": 20,
            "valid": False,
            "reason": "No State Medical Council provided.",
        }

    code = state_council_code.strip().upper()

    if code in VALID_STATE_COUNCIL_CODES:
        return {
            "score": 20,
            "max_score": 20,
            "valid": True,
            "council_name": VALID_STATE_COUNCIL_CODES[code],
            "reason": f"Valid council: {VALID_STATE_COUNCIL_CODES[code]}.",
        }

    return {
        "score": 0,
        "max_score": 20,
        "valid": False,
        "reason": f"'{state_council_code}' is not a recognized State Medical Council code.",
    }
