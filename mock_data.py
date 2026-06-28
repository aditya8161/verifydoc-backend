"""
mock_data.py
-------------
Local fallback dataset that mimics records from the NMC Indian Medical
Register (IMR). This is used in two situations:

1. As a DEMO dataset so the prototype always works reliably during a live
   demo, even if the real NMC API is slow/unreachable/rate-limited.
2. As a FALLBACK if the live NMC API call fails for any reason (network
   issue, endpoint format change, timeout).

IMPORTANT (be honest with whoever you show this to):
The NMC exposes a public-ish REST surface at nmc.org.in/MCIRest/ which
backs their own registry search UI. It is undocumented and can change
without notice. This prototype attempts a live call first
(see checkers/nmc_checker.py) and falls back to this local dataset if
that call fails. In a real Practo integration, this would be replaced
by an official NMC data-sharing agreement or a maintained verification
API (e.g. via licensed KYC providers that already integrate with NMC).
"""

# A handful of realistic-looking REAL-STYLE registrations (for "verified" demo)
# and a handful of FAKE / fraudulent-style entries (for "suspicious" demo).
DOCTOR_DB = [
    {
        "reg_number": "12345",
        "state_council_code": "MMC",  # Maharashtra Medical Council
        "name": "Dr. Anjali Sharma",
        "qualification": "MBBS, MD (General Medicine)",
        "year_of_registration": 2011,
        "university": "Grant Medical College, Mumbai",
        "status": "active",
        "is_foreign_graduate": False,
    },
    {
        "reg_number": "98765",
        "state_council_code": "DMC",  # Delhi Medical Council
        "name": "Dr. Rohan Verma",
        "qualification": "MBBS",
        "year_of_registration": 2016,
        "university": "Maulana Azad Medical College, Delhi",
        "status": "active",
        "is_foreign_graduate": False,
    },
    {
        "reg_number": "55321",
        "state_council_code": "KMC",  # Karnataka Medical Council
        "name": "Dr. Lakshmi Iyer",
        "qualification": "MBBS, MS (Orthopedics)",
        "year_of_registration": 2005,
        "university": "Bangalore Medical College",
        "status": "active",
        "is_foreign_graduate": False,
    },
    {
        "reg_number": "77410",
        "state_council_code": "TNMC",  # Tamil Nadu Medical Council
        "name": "Dr. Faisal Ahmed",
        "qualification": "MBBS (FMGE Cleared)",
        "year_of_registration": 2019,
        "university": "Foreign Medical Graduate (FMGE Qualified)",
        "status": "active",
        "is_foreign_graduate": True,
    },
    {
        "reg_number": "30221",
        "state_council_code": "WBMC",  # West Bengal Medical Council
        "name": "Dr. Sneha Banerjee",
        "qualification": "MBBS, DGO",
        "year_of_registration": 2013,
        "university": "Calcutta National Medical College",
        "status": "suspended",   # demonstrates a real but flagged record
        "is_foreign_graduate": False,
    },
]

# Recognized state medical council codes (subset, for format validation demo)
VALID_STATE_COUNCIL_CODES = {
    "MMC": "Maharashtra Medical Council",
    "DMC": "Delhi Medical Council",
    "KMC": "Karnataka Medical Council",
    "TNMC": "Tamil Nadu Medical Council",
    "WBMC": "West Bengal Medical Council",
    "GMC": "Gujarat Medical Council",
    "RMC": "Rajasthan Medical Council",
    "UPMC": "Uttar Pradesh Medical Council",
    "PMC": "Punjab Medical Council",
    "TSMC": "Telangana State Medical Council",
}

# NMC-recognized medical colleges (subset, for demo qualification cross-check)
RECOGNIZED_COLLEGES = {
    "grant medical college, mumbai",
    "maulana azad medical college, delhi",
    "bangalore medical college",
    "calcutta national medical college",
    "armed forces medical college",
    "christian medical college, vellore",
    "all india institute of medical sciences, delhi",
    "kasturba medical college, manipal",
}

# Red-flag phrases commonly seen in fraudulent doctor / clinic profiles
RED_FLAG_KEYWORDS = [
    "guaranteed cure",
    "100% cure",
    "no consultation fee",
    "miracle treatment",
    "instant recovery",
    "cure in one sitting",
    "no side effects guaranteed",
    "secret formula",
    "ayurvedic guaranteed",
    "lowest fee guaranteed",
    "free medicine for all",
    "no degree required",
    "online prescription instantly",
    "no checkup needed",
    "permanent cure",
]
