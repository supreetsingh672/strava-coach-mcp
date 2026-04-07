import json
from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP
from strava_coach.strava import (
    get_athlete,
    get_activities,
    filter_runs,
    summarize_run,
    meters_to_km,
    format_duration,
    seconds_to_pace,
)

mcp = FastMCP("strava-coach")


@mcp.tool()
def get_athlete_profile() -> str:
    """Get the authenticated athlete's Strava profile summary."""
    athlete = get_athlete()
    return json.dumps({
        "name": f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip(),
        "username": athlete.get("username"),
        "city": athlete.get("city"),
        "country": athlete.get("country"),
        "followers": athlete.get("follower_count"),
        "following": athlete.get("friend_count"),
        "all_run_totals": athlete.get("all_run_totals"),
        "ytd_run_totals": athlete.get("ytd_run_totals"),
    }, indent=2)


@mcp.tool()
def get_recent_runs(count: int = 10) -> str:
    """
    Fetch the most recent runs from Strava.

    Args:
        count: Number of recent runs to fetch (default 10, max 50)
    """
    count = min(count, 50)
    after = int((datetime.now() - timedelta(days=180)).timestamp())
    activities = get_activities(after=after, per_page=50)
    runs = filter_runs(activities)
    runs = runs[:count]

    if not runs:
        return json.dumps({"message": "No runs found in the last 6 months."})

    return json.dumps([summarize_run(r) for r in runs], indent=2)


@mcp.tool()
def get_weekly_stats(weeks_back: int = 0) -> str:
    """
    Get running stats for a specific week.

    Args:
        weeks_back: 0 = current week, 1 = last week, 2 = two weeks ago, etc.
    """
    today = datetime.now()
    start_of_week = today - timedelta(days=today.weekday()) - timedelta(weeks=weeks_back)
    start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_week = start_of_week + timedelta(days=7)

    after = int(start_of_week.timestamp())
    before = int(min(end_of_week, today).timestamp())

    activities = get_activities(after=after, before=before, per_page=100)
    runs = filter_runs(activities)

    if not runs:
        label = "This week" if weeks_back == 0 else f"{weeks_back} week(s) ago"
        return json.dumps({"week": label, "message": "No runs recorded this week."})

    total_km = sum(r.get("distance", 0) for r in runs) / 1000
    total_sec = sum(r.get("moving_time", 0) for r in runs)
    avg_pace_mps = sum(r.get("average_speed", 0) for r in runs) / len(runs)
    avg_hr_vals = [r["average_heartrate"] for r in runs if r.get("average_heartrate")]

    label = "This week" if weeks_back == 0 else f"{weeks_back} week(s) ago"

    return json.dumps({
        "week": label,
        "period": f"{start_of_week.strftime('%b %d')} – {end_of_week.strftime('%b %d, %Y')}",
        "total_runs": len(runs),
        "total_km": round(total_km, 2),
        "total_time": format_duration(total_sec),
        "avg_pace": seconds_to_pace(1 / avg_pace_mps if avg_pace_mps else 0),
        "avg_hr": round(sum(avg_hr_vals) / len(avg_hr_vals)) if avg_hr_vals else None,
        "runs": [summarize_run(r) for r in runs],
    }, indent=2)


@mcp.tool()
def get_monthly_stats(months_back: int = 0) -> str:
    """
    Get running stats for a specific month, with week-by-week breakdown.

    Args:
        months_back: 0 = current month, 1 = last month, etc.
    """
    today = datetime.now()
    year = today.year
    month = today.month - months_back

    while month <= 0:
        month += 12
        year -= 1

    start = datetime(year, month, 1)
    if month == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)

    after = int(start.timestamp())
    before = int(min(end, today).timestamp())

    activities = get_activities(after=after, before=before, per_page=100)
    runs = filter_runs(activities)

    label = start.strftime("%B %Y")

    if not runs:
        return json.dumps({"month": label, "message": "No runs recorded this month."})

    total_km = sum(r.get("distance", 0) for r in runs) / 1000
    total_sec = sum(r.get("moving_time", 0) for r in runs)
    avg_hr_vals = [r["average_heartrate"] for r in runs if r.get("average_heartrate")]

    # Week breakdown
    weeks = {}
    for r in runs:
        date = datetime.fromisoformat(r["start_date_local"][:10])
        week_num = date.isocalendar()[1]
        if week_num not in weeks:
            weeks[week_num] = {"runs": 0, "km": 0}
        weeks[week_num]["runs"] += 1
        weeks[week_num]["km"] += r.get("distance", 0) / 1000

    week_breakdown = [
        {"week": f"Week {i+1}", "runs": v["runs"], "km": round(v["km"], 2)}
        for i, (_, v) in enumerate(sorted(weeks.items()))
    ]

    return json.dumps({
        "month": label,
        "total_runs": len(runs),
        "total_km": round(total_km, 2),
        "total_time": format_duration(total_sec),
        "avg_hr": round(sum(avg_hr_vals) / len(avg_hr_vals)) if avg_hr_vals else None,
        "week_breakdown": week_breakdown,
        "runs": [summarize_run(r) for r in runs],
    }, indent=2)


@mcp.tool()
def get_coaching_summary(weeks: int = 4) -> str:
    """
    Get a structured training load summary for AI coaching analysis.
    Covers the last N weeks with trends, load, and patterns.

    Args:
        weeks: Number of weeks to analyze (default 4)
    """
    after = int((datetime.now() - timedelta(weeks=weeks)).timestamp())
    activities = get_activities(after=after, per_page=100)
    runs = filter_runs(activities)

    if not runs:
        return json.dumps({"message": f"No runs in the last {weeks} weeks."})

    total_km = sum(r.get("distance", 0) for r in runs) / 1000
    total_sec = sum(r.get("moving_time", 0) for r in runs)
    speeds = [r["average_speed"] for r in runs if r.get("average_speed")]
    avg_pace = seconds_to_pace(1 / (sum(speeds) / len(speeds))) if speeds else "N/A"
    avg_hr_vals = [r["average_heartrate"] for r in runs if r.get("average_heartrate")]

    # Week-by-week km for trend
    weekly_km = {}
    for r in runs:
        date = datetime.fromisoformat(r["start_date_local"][:10])
        week_start = (date - timedelta(days=date.weekday())).strftime("%b %d")
        weekly_km[week_start] = weekly_km.get(week_start, 0) + r.get("distance", 0) / 1000

    weekly_list = [{"week_of": k, "km": round(v, 2)} for k, v in sorted(weekly_km.items())]

    # Longest run
    longest = max(runs, key=lambda r: r.get("distance", 0))

    return json.dumps({
        "analysis_period": f"Last {weeks} weeks",
        "total_runs": len(runs),
        "total_km": round(total_km, 2),
        "avg_weekly_km": round(total_km / weeks, 2),
        "total_time": format_duration(total_sec),
        "avg_pace": avg_pace,
        "avg_hr": round(sum(avg_hr_vals) / len(avg_hr_vals)) if avg_hr_vals else None,
        "longest_run_km": meters_to_km(longest.get("distance", 0)),
        "weekly_volume_trend": weekly_list,
        "runs_per_week": round(len(runs) / weeks, 1),
        "coaching_note": (
            "Use this data to assess training load, volume trends, pace improvement, "
            "and recovery needs. Weekly volume trend shows progression or regression. "
            "Provide specific, actionable coaching advice based on the numbers."
        ),
    }, indent=2)


if __name__ == "__main__":
    mcp.run()
