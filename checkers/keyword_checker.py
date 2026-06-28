"""
keyword_checker.py
--------------------
Scans the doctor's profile bio / clinic description for red-flag phrases
commonly used by fraudulent or quack practitioners
(e.g. "100% cure", "guaranteed cure", "no degree required").

Max score: 20 points
"""

from mock_data import RED_FLAG_KEYWORDS


def check_keywords(bio_text: str) -> dict:
    if not bio_text or not bio_text.strip():
        return {
            "score": 20,
            "max_score": 20,
            "flags_found": [],
            "reason": "No bio/description provided — nothing suspicious detected.",
        }

    text_norm = bio_text.lower()
    flags_found = [kw for kw in RED_FLAG_KEYWORDS if kw in text_norm]

    if not flags_found:
        return {
            "score": 20,
            "max_score": 20,
            "flags_found": [],
            "reason": "No red-flag keywords found in profile description.",
        }

    # Deduct points proportional to how many flags were found, floor at 0
    penalty_per_flag = 7
    score = max(0, 20 - penalty_per_flag * len(flags_found))

    return {
        "score": score,
        "max_score": 20,
        "flags_found": flags_found,
        "reason": f"Found {len(flags_found)} red-flag phrase(s): {', '.join(flags_found)}.",
    }
