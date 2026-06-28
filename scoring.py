"""
scoring.py
-----------
Combines the 4 check results into a single Trust Score (0-100) and
determines the verdict + human-readable reasons list.

Verdict bands:
  70-100 -> VERIFIED   -> Allow profile to go live with "NMC-Verified" badge
  40-69  -> NEEDS REVIEW -> Hold for manual Trust & Safety review
  0-39   -> SUSPICIOUS -> Block profile creation, show reasons to user
"""


def compute_verdict(total_score: int) -> dict:
    if total_score >= 70:
        return {
            "verdict": "VERIFIED",
            "badge": "✅ NMC-Verified",
            "action": "Profile allowed to go live with a verified badge.",
        }
    elif total_score >= 40:
        return {
            "verdict": "NEEDS REVIEW",
            "badge": "⚠️ Pending Review",
            "action": "Profile queued for manual review by Trust & Safety team before going live.",
        }
    else:
        return {
            "verdict": "SUSPICIOUS",
            "badge": "❌ Blocked",
            "action": "Profile creation blocked. Doctor shown specific reasons and remediation steps.",
        }


def build_reasons_list(nmc_result: dict, council_result: dict, qual_result: dict, keyword_result: dict) -> list:
    reasons = []
    reasons.append(nmc_result.get("reason", ""))
    reasons.append(council_result.get("reason", ""))
    reasons.append(qual_result.get("reason", ""))
    reasons.append(keyword_result.get("reason", ""))
    return [r for r in reasons if r]


def score_doctor(nmc_result: dict, council_result: dict, qual_result: dict, keyword_result: dict) -> dict:
    total = (
        nmc_result["score"]
        + council_result["score"]
        + qual_result["score"]
        + keyword_result["score"]
    )
    verdict_info = compute_verdict(total)
    reasons = build_reasons_list(nmc_result, council_result, qual_result, keyword_result)

    return {
        "total_score": total,
        "max_score": 100,
        **verdict_info,
        "reasons": reasons,
        "checks": {
            "nmc_registration": nmc_result,
            "state_council": council_result,
            "qualification": qual_result,
            "keyword_scan": keyword_result,
        },
    }
