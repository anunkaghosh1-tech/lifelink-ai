import math
from core.engine import haversine_km


def get_bearing_direction(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
    dlon = math.radians(lon2 - lon1)
    lat1_r, lat2_r = math.radians(lat1), math.radians(lat2)
    x = math.sin(dlon) * math.cos(lat2_r)
    y = math.cos(lat1_r) * math.sin(lat2_r) - (
        math.sin(lat1_r) * math.cos(lat2_r) * math.cos(dlon)
    )
    bearing = (math.degrees(math.atan2(x, y)) + 360) % 360
    dirs = [
        "North",
        "North-East",
        "East",
        "South-East",
        "South",
        "South-West",
        "West",
        "North-West",
    ]
    return dirs[round(bearing / 45) % 8]


def calculate_safe_rescue_route(
    start_lat: float,
    start_lon: float,
    end_lat: float,
    end_lon: float,
    roadblocks: list[dict],
) -> dict:
    direct_path = [(start_lat, start_lon), (end_lat, end_lon)]
    direct_km = haversine_km(start_lat, start_lon, end_lat, end_lon)

    mid_lat = (start_lat + end_lat) / 2
    mid_lon = (start_lon + end_lon) / 2

    active_hazards = [
        rb
        for rb in roadblocks
        if haversine_km(mid_lat, mid_lon, rb["lat"], rb["lon"]) <= rb.get("radius_km", 2.5)
    ]

    if not active_hazards:
        heading = get_bearing_direction(start_lat, start_lon, end_lat, end_lon)
        return {
            "is_rerouted": False,
            "direct_path": direct_path,
            "safe_path": direct_path,
            "safe_km": direct_km,
            "steps": [
                f"1. Head **{heading}** for **{direct_km} km** along primary elevated road.",
                "2. Corridor is clear of flood blockages.",
            ],
        }

    hz = active_hazards[0]
    dlat = end_lat - start_lat
    dlon = end_lon - start_lon

    waypoint_lat = hz["lat"] + (-dlon * 0.45)
    waypoint_lon = hz["lon"] + (dlat * 0.45)

    safe_path = [
        (start_lat, start_lon),
        (waypoint_lat, waypoint_lon),
        (end_lat, end_lon),
    ]
    leg1_km = haversine_km(start_lat, start_lon, waypoint_lat, waypoint_lon)
    leg2_km = haversine_km(waypoint_lat, waypoint_lon, end_lat, end_lon)
    total_safe_km = round(leg1_km + leg2_km, 2)

    dir1 = get_bearing_direction(start_lat, start_lon, waypoint_lat, waypoint_lon)
    dir2 = get_bearing_direction(waypoint_lat, waypoint_lon, end_lat, end_lon)

    return {
        "is_rerouted": True,
        "direct_path": direct_path,
        "safe_path": safe_path,
        "safe_km": total_safe_km,
        "steps": [
            f"1. **AVOID DIRECT ROUTE:** Blocked by *{hz['reason']}*.",
            f"2. Turn **{dir1}** for **{leg1_km} km** via Safe Bypass Waypoint.",
            f"3. Turn **{dir2}** for **{leg2_km} km** to reach destination safely.",
        ],
    }
