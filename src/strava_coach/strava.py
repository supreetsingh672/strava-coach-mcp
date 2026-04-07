import os
import time
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://www.strava.com/api/v3"
TOKEN_URL = "https://www.strava.com/api/v3/oauth/token"


def _load_tokens() -> dict:
    token_file = os.path.expanduser("~/.strava_coach_tokens.json")
    if not os.path.exists(token_file):
        raise RuntimeError(
            "No Strava tokens found. Run `python scripts/auth.py` first to authenticate."
        )
    import json
    with open(token_file) as f:
        return json.load(f)


def _save_tokens(tokens: dict):
    import json
    token_file = os.path.expanduser("~/.strava_coach_tokens.json")
    with open(token_file, "w") as f:
        json.dump(tokens, f, indent=2)


def get_access_token() -> str:
    tokens = _load_tokens()
    if tokens["expires_at"] > time.time() + 60:
        return tokens["access_token"]

    # Refresh
    resp = requests.post(TOKEN_URL, data={
        "client_id": os.getenv("STRAVA_CLIENT_ID"),
        "client_secret": os.getenv("STRAVA_CLIENT_SECRET"),
        "grant_type": "refresh_token",
        "refresh_token": tokens["refresh_token"],
    })
    resp.raise_for_status()
    new_tokens = resp.json()
    _save_tokens(new_tokens)
    return new_tokens["access_token"]


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_access_token()}"}


def get_athlete() -> dict:
    resp = requests.get(f"{BASE_URL}/athlete", headers=_headers())
    resp.raise_for_status()
    return resp.json()


def get_activities(after: int = None, before: int = None, per_page: int = 100) -> list:
    params = {"per_page": per_page, "page": 1}
    if after:
        params["after"] = after
    if before:
        params["before"] = before

    all_activities = []
    while True:
        resp = requests.get(f"{BASE_URL}/athlete/activities", headers=_headers(), params=params)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        all_activities.extend(batch)
        if len(batch) < per_page:
            break
        params["page"] += 1

    return all_activities


def filter_runs(activities: list) -> list:
    return [a for a in activities if a.get("sport_type") in ("Run", "TrailRun", "VirtualRun")]


def meters_to_km(m: float) -> float:
    return round(m / 1000, 2)


def seconds_to_pace(seconds_per_meter: float) -> str:
    if not seconds_per_meter or seconds_per_meter == 0:
        return "N/A"
    spm = seconds_per_meter * 1000  # seconds per km
    mins = int(spm // 60)
    secs = int(spm % 60)
    return f"{mins}:{secs:02d} /km"


def format_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}h {m}m"
    return f"{m}m {s}s"


def summarize_run(activity: dict) -> dict:
    return {
        "id": activity["id"],
        "name": activity.get("name", "Run"),
        "date": activity["start_date_local"][:10],
        "distance_km": meters_to_km(activity.get("distance", 0)),
        "duration": format_duration(activity.get("moving_time", 0)),
        "moving_time_sec": activity.get("moving_time", 0),
        "avg_pace": seconds_to_pace(activity.get("average_speed", 0) and 1 / activity["average_speed"]),
        "avg_hr": activity.get("average_heartrate"),
        "max_hr": activity.get("max_heartrate"),
        "elevation_m": round(activity.get("total_elevation_gain", 0), 1),
        "kudos": activity.get("kudos_count", 0),
        "type": activity.get("sport_type", "Run"),
    }
