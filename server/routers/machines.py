from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from fastapi import APIRouter, Query
from dateutil import parser as dtparser

from server.dependencies import get_client

router = APIRouter()

_RUNTIME_TYPES = ("Unattended", "TestAutomation")


def _format_dt(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    try:
        return dtparser.parse(raw).isoformat()
    except Exception:
        return raw


def _get_license_runtimes(client, robot_type: str) -> list:
    """
    Fields used: HostMachineName, MachineName (template), MachineId,
                 IsLicensed, IsOnline, Runtimes, ExecutingCount
    """
    try:
        response = client.get_odata(
            f"/odata/LicensesRuntime/UiPath.Server.Configuration.OData.GetLicensesRuntime(robotType='{robot_type}')",
            top=2000,
        )
        return response.get("value", [])
    except Exception as e:
        print(f"[machines] GetLicensesRuntime({robot_type}) failed: {e}")
        return []


def _get_machine_sessions(client, machine_id: int) -> list:
    """Returns sessions for a given machine template, used only for ReportingTime."""
    try:
        response = client.get_odata(
            f"/odata/Sessions/UiPath.Server.Configuration.OData.GetMachineSessions(key={machine_id})",
            orderby="ReportingTime desc",
            top=200,
        )
        return response.get("value", [])
    except Exception as e:
        print(f"[machines] GetMachineSessions({machine_id}) failed: {e}")
        return []


def _compute_status(record: dict) -> str:
    is_online = record.get("IsOnline", False)
    is_licensed = record.get("IsLicensed", False)
    runtimes = record.get("Runtimes") or 0
    executing = record.get("ExecutingCount") or 0

    if not is_online:
        return "Disconnected"
    if not is_licensed:
        return "Not available"
    if runtimes > 0 and executing >= runtimes:
        return "In Use"
    return "Available"


@router.get("/machines")
def get_machines(folder_id: Optional[int] = Query(None)):
    client = get_client(folder_id)

    # Step 1: fetch LicensesRuntime for both robot types in parallel
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_unattended = pool.submit(_get_license_runtimes, client, "Unattended")
        f_test = pool.submit(_get_license_runtimes, client, "TestAutomation")
        all_runtimes = f_unattended.result() + f_test.result()

    # Step 2: build per-hostname rows from LicensesRuntime
    # Key: HostMachineName. If two entries exist for same host (one per robot type),
    # prefer the highest-priority status.
    _STATUS_RANK = {"In Use": 3, "Available": 2, "Not available": 1, "Disconnected": 0}

    hosts: dict[str, dict] = {}
    machine_ids: set[int] = set()

    for r in all_runtimes:
        hostname = r.get("HostMachineName") or ""
        if not hostname:
            continue

        mid = r.get("MachineId")
        if mid:
            machine_ids.add(mid)

        status = _compute_status(r)
        is_licensed = bool(r.get("IsLicensed"))
        template = r.get("MachineName") or "N/A"

        if hostname not in hosts:
            hosts[hostname] = {
                "hostname": hostname,
                "machine_template": template,
                "status": status,
                "is_licensed": is_licensed,
                "last_seen": None,
                "_machine_id": mid,
            }
        else:
            existing = hosts[hostname]
            if _STATUS_RANK.get(status, 0) > _STATUS_RANK.get(existing["status"], 0):
                existing["status"] = status
            if is_licensed:
                existing["is_licensed"] = True
            if template != "N/A":
                existing["machine_template"] = template

    # Step 3: fetch sessions per machine template in parallel to get last_seen per hostname
    def fetch_sessions(machine_id: int):
        return machine_id, _get_machine_sessions(client, machine_id)

    # hostname → most recent ReportingTime (ISO string)
    last_seen_map: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=min(8, len(machine_ids) or 1)) as pool:
        futures = {pool.submit(fetch_sessions, mid): mid for mid in machine_ids}
        for future in as_completed(futures):
            machine_id, sessions = future.result()
            for s in sessions:
                h = s.get("HostMachineName") or ""
                rt = _format_dt(s.get("ReportingTime"))
                if h and rt:
                    if h not in last_seen_map or rt > last_seen_map[h]:
                        last_seen_map[h] = rt

    # Step 4: attach last_seen and clean up internal fields
    result = []
    for row in sorted(hosts.values(), key=lambda h: h["hostname"]):
        row["last_seen"] = last_seen_map.get(row["hostname"])
        row.pop("_machine_id", None)
        result.append(row)

    # Summary counts
    summary = {"Available": 0, "In Use": 0, "Not available": 0, "Disconnected": 0}
    for row in result:
        s = row["status"]
        if s in summary:
            summary[s] += 1

    return {"machines": result, "summary": summary}
