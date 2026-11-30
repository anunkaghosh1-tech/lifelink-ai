import hashlib
import math
import time
from datetime import datetime


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def compute_triage_score(
    people: int,
    water_level_ft: float,
    medical_need: str,
    vulnerable_group: bool,
) -> tuple[int, str]:
    score = min(people * 5, 25)
    score += min(int(water_level_ft * 6), 30)

    med_weights = {
        "None": 0,
        "Food & Drinking Water": 10,
        "Basic First Aid": 15,
        "Insulin / Critical Meds": 25,
        "Dialysis / Oxygen / Emergency": 30,
    }
    score += med_weights.get(medical_need, 0)
    if vulnerable_group:
        score += 15

    score = min(score, 100)
    if score >= 75:
        return score, "CRITICAL"
    if score >= 45:
        return score, "HIGH"
    return score, "MODERATE"


def encode_offline_sms(
    sos_id: str,
    lat: float,
    lon: float,
    people: int,
    med_code: str,
    vuln: bool,
) -> str:
    v_flag = "1" if vuln else "0"
    return f"LLAI|{sos_id}|{lat:.4f},{lon:.4f}|P:{people}|M:{med_code}|V:{v_flag}"


def generate_shelter_token(shelter_id: str, sos_id: str) -> str:
    bucket = int(time.time() // 3600)
    raw = f"{shelter_id}:{sos_id}:{bucket}:LIFELINK_AI_ESCROW_SALT"
    return hashlib.sha256(raw.encode()).hexdigest()[:6].upper()


def calculate_payout(distance_km: float, people: int, priority: str) -> int:
    base = 120
    dist_bonus = int(distance_km * 25)
    headcount_bonus = people * 40
    urgency_bonus = 100 if priority == "CRITICAL" else 40
    return base + dist_bonus + headcount_bonus + urgency_bonus


def now_str() -> str:
    return datetime.now().strftime("%H:%M:%S")
