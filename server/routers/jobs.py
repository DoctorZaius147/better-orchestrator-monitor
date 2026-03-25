from typing import Optional
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from fastapi import APIRouter, Query
from dateutil import parser as dtparser

from server.dependencies import get_client
from api.endpoints.jobs import JobsAPI

router = APIRouter()
_executor = ThreadPoolExecutor(max_workers=6)


def _map_job(job: dict) -> dict:
    release = job.get("Release") or {}
    robot = job.get("Robot") or {}
    machine = job.get("Machine") or {}

    start_time_raw = job.get("StartTime")
    duration_seconds = None
    if start_time_raw and job.get("State") == "Running":
        try:
            start = dtparser.parse(start_time_raw)
            now = datetime.now(start.tzinfo) if start.tzinfo else datetime.utcnow()
            duration_seconds = int((now - start).total_seconds())
        except Exception:
            pass

    return {
        "id": job.get("Id"),
        "process": release.get("Name") or job.get("ReleaseName") or "N/A",
        "robot": robot.get("Name", "N/A"),
        "machine": machine.get("Name") or job.get("HostMachineName") or "N/A",
        "hostname": job.get("HostMachineName") or "N/A",
        "state": job.get("State", "Unknown"),
        "start_time": start_time_raw,
        "duration_seconds": duration_seconds,
        "priority": job.get("JobPriority", "Normal"),
    }


@router.get("/jobs")
def get_jobs(folder_id: Optional[int] = Query(None)):
    client = get_client(folder_id)
    api = JobsAPI(client)

    import concurrent.futures
    with ThreadPoolExecutor(max_workers=3) as pool:
        f_running = pool.submit(api.get_running_jobs)
        f_pending = pool.submit(api.get_pending_jobs)
        f_faulted = pool.submit(api.get_faulted_jobs)
        running = f_running.result()
        pending = f_pending.result()
        faulted = f_faulted.result()

    return {
        "running": [_map_job(j) for j in running],
        "pending": [_map_job(j) for j in pending],
        "faulted": [_map_job(j) for j in faulted],
    }
