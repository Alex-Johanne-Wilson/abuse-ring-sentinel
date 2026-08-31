"""
Configuration and constants for the Synthetic Payment Data Generator.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon
"""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_FILE = DATA_DIR / "synthetic_payment_data.csv"

# Global Random Seed for reproducibility
DEFAULT_RANDOM_SEED = 42

# Dataset Scale Configuration
DEFAULT_NUM_USERS = 3500
DEFAULT_NUM_MERCHANTS = 120
DEFAULT_NUM_DAYS = 45
START_DATE = "2025-01-01 00:00:00"

# Target Transaction Volume
TARGET_TOTAL_TRANSACTIONS = 25000

# Fraud vs Legitimate Composition
# Fraud should be roughly 10-12% of total transactions (realistic for fraud evaluation benchmarks)
TARGET_FRAUD_RATIO = 0.10

# Scenario Distribution & Target Counts
NUM_LEGITIMATE_FAMILIES = 80       # 2-4 users sharing a device/IP
NUM_LEGITIMATE_OFFICES = 20        # 10-25 users sharing a public IP
NUM_LEGITIMATE_CAFES = 15          # 8-15 users sharing an IP
NUM_LEGITIMATE_HIGH_VOL_MERCHANTS = 15  # Trusted popular beneficiaries/merchants

# Fraud Ring Counts per Archetype
NUM_SHARED_DEVICE_RINGS = 12
NUM_SHARED_IP_RINGS = 12
NUM_BENEFICIARY_RINGS = 10
NUM_COORDINATED_BURST_RINGS = 10
NUM_MULTI_HOP_RINGS = 8
NUM_RISKY_EXPANSION_RINGS = 8
NUM_INDIVIDUAL_FRAUD_USERS = 40

# Entity pools
LOCATIONS = [
    "Mumbai", "Bengaluru", "Delhi NCR", "Hyderabad", "Pune", 
    "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow", 
    "Chandigarh", "Indore", "Coimbatore", "Kochi", "Surat"
]

LOCATION_WEIGHTS = [
    0.20, 0.18, 0.16, 0.12, 0.08, 
    0.06, 0.05, 0.04, 0.03, 0.02, 
    0.015, 0.015, 0.01, 0.01, 0.01
]
# Normalize to guarantee exact sum = 1.0
_loc_sum = sum(LOCATION_WEIGHTS)
LOCATION_WEIGHTS = [w / _loc_sum for w in LOCATION_WEIGHTS]

PAYMENT_METHODS = ["UPI", "CREDIT_CARD", "DEBIT_CARD", "NET_BANKING", "WALLET"]
PAYMENT_METHOD_WEIGHTS = [0.55, 0.20, 0.12, 0.08, 0.05]
_pm_sum = sum(PAYMENT_METHOD_WEIGHTS)
PAYMENT_METHOD_WEIGHTS = [w / _pm_sum for w in PAYMENT_METHOD_WEIGHTS]

# Indian ISP IPv4 Subnets (realistic IP generation)
ISP_IP_PREFIXES = [
    "49.36.",    # Reliance Jio
    "103.21.",   # ACT Fibernet
    "122.160.",  # Airtel Broadband
    "152.57.",   # Jio Fiber
    "182.73.",   # Tata Teleservices
    "117.192.",  # BSNL
    "14.139.",   # National Knowledge Network / Universities
    "115.112."   # Corporate Leased Lines
]

# Archetype Names
ARCHETYPE_LEGIT_STANDARD = "legitimate_standard"
ARCHETYPE_LEGIT_LOOKALIKE = "legitimate_lookalike"
ARCHETYPE_SHARED_DEVICE = "shared_device_ring"
ARCHETYPE_SHARED_IP = "shared_ip_ring"
ARCHETYPE_BENEFICIARY_RING = "beneficiary_centered_ring"
ARCHETYPE_COORDINATED_BURST = "coordinated_burst_ring"
ARCHETYPE_MULTI_HOP = "multi_hop_ring"
ARCHETYPE_RISKY_EXPANSION = "risky_expansion_ring"
ARCHETYPE_INDIVIDUAL_FRAUD = "individual_fraud"

# Look-alike Network Types
LOOKALIKE_FAMILY = "family_shared_device"
LOOKALIKE_OFFICE = "corporate_shared_ip"
LOOKALIKE_CAFE = "cyber_cafe_shared_ip"
LOOKALIKE_MERCHANT = "trusted_shared_beneficiary"
