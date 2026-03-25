"""
Triggers router — computes cron occurrences server-side using the same
apscheduler 3.x + pytz logic as the original triggers_tab.py.

Requires apscheduler>=3.10.0,<4 (v4 has a completely different API).
"""
from typing import Optional
from datetime import datetime, timedelta
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from fastapi import APIRouter, Query
import pytz
from apscheduler.triggers.cron import CronTrigger
from dateutil import parser as dtparser

from server.dependencies import get_client, get_config
from api.endpoints.folders import FoldersAPI
from api.endpoints.schedules import SchedulesAPI

router = APIRouter()

_COMMON_TIMEZONES = [
    "UTC",
    "America/New_York",                  # EST/EDT
    "America/Chicago",
    "America/Los_Angeles",
    "America/Santiago",
    "America/Buenos_Aires",              # Argentina (no DST)
    "America/Sao_Paulo",                 # Brazil
    "Europe/London",
    "Europe/Paris",
    "Asia/Shanghai",                     # Beijing
    "Asia/Tokyo",
]


def _compute_occurrences(schedules: list, display_tz_str: str, week_start: datetime) -> dict:
    """
    Given a flat list of schedule dicts, return a mapping of
    date-string (YYYY-MM-DD) → list of occurrence dicts for the 7-day
    window starting at week_start (in display_tz).
    """
    try:
        display_tz = pytz.timezone(display_tz_str)
    except Exception:
        display_tz = pytz.utc

    # Window: [week_start, week_end)
    week_start_aware = week_start if week_start.tzinfo else display_tz.localize(week_start)
    week_end_aware = week_start_aware + timedelta(days=7)

    by_date: dict = defaultdict(list)
    seen_ids: set = set()

    for schedule in schedules:
        sid = schedule.get("Id")
        if sid and sid in seen_ids:
            continue
        if sid:
            seen_ids.add(sid)

        cron_expr = schedule.get("StartProcessCron")
        if not cron_expr:
            continue

        # Use IANA timezone; fall back to UTC if missing or invalid
        tz_name = schedule.get("TimeZoneIana") or "UTC"
        try:
            tz = pytz.timezone(tz_name)
        except Exception:
            tz = pytz.utc

        try:
            fields = cron_expr.strip().split()
            # Accept 5-field (standard), 6-field (with seconds), or 7-field (Quartz)
            if len(fields) == 5:
                min_, hour, dom, month, dow = fields
                sec = "0"
                year = None
            elif len(fields) == 6:
                sec, min_, hour, dom, month, dow = fields
                year = None
            elif len(fields) == 7:
                sec, min_, hour, dom, month, dow, year = fields
                year = year if year != "*" else None
            else:
                continue

            # Quartz uses "?" as wildcard for dom/dow — apscheduler wants "*"
            if dom == "?":
                dom = "*"
            if dow == "?":
                dow = "*"

            trigger = CronTrigger(
                second=sec,
                minute=min_,
                hour=hour,
                day=dom,
                month=month,
                day_of_week=dow,
                year=year,
                timezone=tz,
            )

            # Start just before the week window so the first get_next_fire_time
            # call can return an occurrence at exactly week_start.
            base_time = week_start_aware - timedelta(seconds=1)
            while True:
                next_occ = trigger.get_next_fire_time(
                    previous_fire_time=base_time,
                    now=base_time,
                )
                if next_occ is None or next_occ >= week_end_aware:
                    break
                base_time = next_occ
                occ_in_display = next_occ.astimezone(display_tz)
                date_key = occ_in_display.strftime("%Y-%m-%d")
                by_date[date_key].append(
                    {
                        "schedule": schedule,
                        "occurrence": occ_in_display,
                    }
                )
        except Exception as e:
            print(f"[triggers] skipping {schedule.get('Name')!r}: {e}")
            continue

    return by_date


def _format_next_run(raw: Optional[str], display_tz: pytz.BaseTzInfo) -> Optional[str]:
    if not raw:
        return None
    try:
        dt = dtparser.parse(raw)
        if dt.tzinfo:
            dt = dt.astimezone(display_tz)
        else:
            dt = pytz.utc.localize(dt).astimezone(display_tz)
        return dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        return raw


def _monday_of_week(dt: datetime, tz: pytz.BaseTzInfo) -> datetime:
    """Return Monday 00:00:00 of the week containing dt, in tz."""
    local = dt.astimezone(tz)
    diff = local.weekday()  # Monday=0, Sunday=6
    monday = local.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=diff)
    return monday


@router.get("/triggers")
def get_triggers(
    timezone: Optional[str] = Query(None),
    week_start: Optional[str] = Query(None),  # ISO date string: YYYY-MM-DD
):
    cfg = get_config()
    display_tz_str = timezone or cfg.timezone
    if display_tz_str not in pytz.all_timezones_set:
        display_tz_str = "UTC"
    display_tz = pytz.timezone(display_tz_str)

    # Determine the Monday that starts the requested week
    if week_start:
        try:
            parsed = datetime.strptime(week_start, "%Y-%m-%d")
            week_start_dt = display_tz.localize(parsed)
        except ValueError:
            week_start_dt = _monday_of_week(datetime.now(pytz.utc), display_tz)
    else:
        week_start_dt = _monday_of_week(datetime.now(pytz.utc), display_tz)

    # Fetch folders, then per-folder schedules in parallel
    base_client = get_client()
    folders = FoldersAPI(base_client).get_all_folders_for_current_user()

    def _fetch_folder_schedules(folder: dict) -> list:
        try:
            folder_client = get_client(folder_id=folder.get("Id"))
            return SchedulesAPI(folder_client).get_time_schedules() or []
        except Exception as e:
            print(f"[triggers] skipping folder {folder.get('DisplayName')!r}: {e}")
            return []

    all_schedules: list = []
    with ThreadPoolExecutor(max_workers=min(8, len(folders) or 1)) as pool:
        futures = {pool.submit(_fetch_folder_schedules, f): f for f in folders}
        for future in as_completed(futures):
            all_schedules.extend(future.result())

    by_date_raw = _compute_occurrences(all_schedules, display_tz_str, week_start_dt)

    calendar: dict = {}
    by_date: dict = {}

    for date_key, entries in by_date_raw.items():
        has_enabled = any(e["schedule"].get("Enabled", False) for e in entries)
        calendar[date_key] = {"has_enabled": has_enabled, "count": len(entries)}
        by_date[date_key] = [
            {
                "schedule_id": e["schedule"].get("Id"),
                "name": e["schedule"].get("Name", "N/A"),
                "process": e["schedule"].get("ReleaseName") or "N/A",
                "enabled": e["schedule"].get("Enabled", False),
                "time": e["occurrence"].strftime("%H:%M:%S"),
                "next_run": _format_next_run(
                    e["schedule"].get("StartProcessNextOccurrence"), display_tz
                ),
            }
            for e in sorted(entries, key=lambda x: x["occurrence"])
        ]

    return {
        "timezone": display_tz_str,
        "available_timezones": _COMMON_TIMEZONES,
        "calendar": calendar,
        "by_date": by_date,
    }
