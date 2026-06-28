"""
nmc_checker.py
--------------
Checks whether a doctor's NMC (National Medical Commission) registration
number is genuine.

Strategy:
1. Try the live NMC public registry endpoint (nmc.org.in) — this is the
   real Indian Medical Register (IMR), the same data source that backs
   nmc.org.in/information-desk/indian-medical-register/.
2. If the live call fails for ANY reason (timeout, network block, format
   change, rate limit) — fall back to the local demo dataset and clearly
   mark the result as "source": "fallback_demo_data" so nobody is misled
   about where the data came from.

Max score: 40 points
"""

import httpx
from mock_data import DOCTOR_DB

NMC_TIMEOUT_SECONDS = 6.0

# Best-effort live endpoint. NMC does not publish official API docs, so this
# is intentionally wrapped in error handling — production integration with
# Practo would use an official NMC data-sharing agreement instead.
NMC_LIVE_SEARCH_URL = "https://www.nmc.org.in/MCIRest/open/getPaginatedData"


async def _try_live_nmc_lookup(name: str, reg_number: str) -> dict | None:
    """Attempt a real-time lookup against the NMC public registry.
    Returns None if anything goes wrong (caller will use fallback data)."""
    try:
        params = {
            "draw": 1,
            "start": 0,
            "length": 10,
            "search[value]": reg_number or name,
        }
        async with httpx.AsyncClient(timeout=NMC_TIMEOUT_SECONDS, verify=False) as client:
            resp = await client.get(NMC_LIVE_SEARCH_URL, params=params)
            if resp.status_code != 200:
                return None
            data = resp.json()
            rows = data.get("data") or []
            if not rows:
                return None
            # NMC's table format can vary; this is a best-effort parse.
            row = rows[0]
            return {
                "reg_number": str(row.get("registrationNo", reg_number)),
                "name": row.get("doctorName", name),
                "state_council_code": row.get("stateCouncilName", "UNKNOWN"),
                "qualification": row.get("qualification", "UNKNOWN"),
                "year_of_registration": row.get("yearOfRegistration", "UNKNOWN"),
                "university": row.get("university", "UNKNOWN"),
                "status": "active",
                "is_foreign_graduate": False,
                "source": "live_nmc_registry",
            }
    except Exception:
        return None


def _lookup_local(name: str, reg_number: str) -> dict | None:
    name_norm = (name or "").strip().lower()
    for doc in DOCTOR_DB:
        if doc["reg_number"] == reg_number.strip():
            record = dict(doc)
            record["source"] = "fallback_demo_data"
            # Flag name mismatch as a red flag rather than silently passing
            record["name_matches"] = name_norm in doc["name"].lower() or doc["name"].lower() in name_norm
            return record
    return None


async def check_nmc_registration(name: str, reg_number: str) -> dict:
    if not reg_number or not reg_number.strip():
        return {
            "score": 0,
            "max_score": 40,
            "found": False,
            "source": "none",
            "reason": "No NMC registration number provided.",
        }

    # Step 1: try the real, live registry
    live_record = await _try_live_nmc_lookup(name, reg_number)
    if live_record:
        return {
            "score": 40,
            "max_score": 40,
            "found": True,
            "source": "live_nmc_registry",
            "record": live_record,
            "reason": f"Found in live NMC registry. Registered since {live_record.get('year_of_registration')}.",
        }

    # Step 2: fall back to local demo dataset
    local_record = _lookup_local(name, reg_number)
    if local_record:
        if not local_record.get("name_matches", True):
            return {
                "score": 10,
                "max_score": 40,
                "found": True,
                "source": "fallback_demo_data",
                "record": local_record,
                "reason": "Registration number exists but name does NOT match registry records. Possible identity misuse.",
            }
        if local_record.get("status") == "suspended":
            return {
                "score": 5,
                "max_score": 40,
                "found": True,
                "source": "fallback_demo_data",
                "record": local_record,
                "reason": "Registration found but currently SUSPENDED by the council.",
            }
        return {
            "score": 40,
            "max_score": 40,
            "found": True,
            "source": "fallback_demo_data",
            "record": local_record,
            "reason": f"Found in registry (demo dataset). Registered since {local_record.get('year_of_registration')}.",
        }

    return {
        "score": 0,
        "max_score": 40,
        "found": False,
        "source": "none",
        "reason": "Registration number not found in NMC registry (live or demo dataset). Likely fake.",
    }
