"""
Diagnostic endpoint — helps identify which session API surfaces HostMachineName
for all machine types. Access via GET /api/debug/sessions.
Remove or restrict this route before production deployment.
"""
from fastapi import APIRouter
from concurrent.futures import ThreadPoolExecutor, as_completed

from server.dependencies import get_client
from api.endpoints.folders import FoldersAPI

router = APIRouter()


@router.get("/debug/sessions")
def debug_sessions():
    client = get_client()

    # 1. GetGlobalSessions
    global_raw = client.get_odata(
        "/odata/Sessions/UiPath.Server.Configuration.OData.GetGlobalSessions",
        orderby="ReportingTime desc",
        top=5000,
    ).get("value", [])

    global_hosts = sorted({s.get("HostMachineName") for s in global_raw if s.get("HostMachineName")})
    global_machine_ids = sorted({s.get("MachineId") for s in global_raw if s.get("MachineId")})

    # 2. Per-folder /odata/Sessions (sample: first 5 folders)
    folders = FoldersAPI(client).get_all_folders_for_current_user()

    def fetch_folder_sessions(folder):
        fid = folder.get("Id")
        fname = folder.get("DisplayName", str(fid))
        try:
            fc = get_client(folder_id=fid)
            sessions = fc.get_odata(
                "/odata/Sessions",
                orderby="ReportingTime desc",
                top=500,
            ).get("value", [])
            hosts = sorted({s.get("HostMachineName") for s in sessions if s.get("HostMachineName")})
            return {"folder": fname, "folder_id": fid, "session_count": len(sessions), "hostnames": hosts}
        except Exception as e:
            return {"folder": fname, "folder_id": fid, "error": str(e)}

    folder_results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch_folder_sessions, f): f for f in folders}
        for future in as_completed(futures):
            folder_results.append(future.result())
    folder_results.sort(key=lambda r: r.get("folder", ""))

    # 3. GetMachineSessionRuntimes (no folder context — returns global runtimes)
    try:
        runtimes_raw = client.get_odata(
            "/odata/Sessions/UiPath.Server.Configuration.OData.GetMachineSessionRuntimes",
            top=1000,
        ).get("value", [])
        runtime_fields = list(runtimes_raw[0].keys()) if runtimes_raw else []
    except Exception as e:
        runtimes_raw = []
        runtime_fields = [f"ERROR: {e}"]

    # 4. Machines list
    machines_raw = client.get_odata("/odata/Machines", orderby="Name", top=1000).get("value", [])
    machine_names = [m.get("Name") for m in machines_raw]

    # 5. GetLicensesRuntime — try Unattended and TestAutomation
    licenses_results = {}
    for robot_type in ("Unattended", "TestAutomation"):
        try:
            lr = client.get_odata(
                f"/odata/LicensesRuntime/UiPath.Server.Configuration.OData.GetLicensesRuntime(robotType='{robot_type}')",
                top=1000,
            ).get("value", [])
            licenses_results[robot_type] = {
                "total": len(lr),
                "fields": list(lr[0].keys()) if lr else [],
                "sample": lr[:5],
            }
        except Exception as e:
            licenses_results[robot_type] = {"error": str(e)}

    return {
        "GetGlobalSessions": {
            "total_sessions": len(global_raw),
            "unique_hostnames": global_hosts,
            "unique_machine_ids": global_machine_ids,
            "sample_fields": list(global_raw[0].keys()) if global_raw else [],
            "sample": global_raw[:3],
        },
        "per_folder_Sessions": folder_results,
        "GetMachineSessionRuntimes": {
            "total": len(runtimes_raw),
            "fields_available": runtime_fields,
            "sample": runtimes_raw[:3] if runtimes_raw else [],
        },
        "GetLicensesRuntime": licenses_results,
        "machines_templates": {
            "total": len(machines_raw),
            "names": machine_names,
        },
    }
