"""
VIGIL System Monitoring Module

Collects real-time system metrics: CPU, memory, disk, uptime, and OS info
for the VIGIL security monitoring dashboard.

Two public surfaces:
    get_system_status()     -> rich 5-field dict (internal, matches spec PDF)
    get_monitoring_report() -> {hostname, os, status} integration shape
                               consumed by the VIGIL backend aggregator
"""

import json
import socket
import time
import platform

import psutil


def get_system_status() -> dict:
    """
    Collect and return real-time system metrics.

    Returns a dictionary with keys: cpu, memory, disk, uptime, os.
    Each metric is collected independently — if one fails, the others
    are still returned. The function never crashes.
    """
    status = {}

    # --- CPU Usage ---
    try:
        # interval=1 makes it sample over 1 second for an accurate reading
        status["cpu"] = psutil.cpu_percent(interval=1)
    except Exception as e:
        status["cpu"] = f"error: {e}"

    # --- Memory ---
    try:
        mem = psutil.virtual_memory()
        status["memory"] = {
            "total": round(mem.total / (1024 ** 3), 2),
            "used": round(mem.used / (1024 ** 3), 2),
            "available": round(mem.available / (1024 ** 3), 2),
            "percent": mem.percent,
        }
    except Exception as e:
        status["memory"] = {"error": str(e)}

    # --- Disk ---
    try:
        disk = psutil.disk_usage("/")
        status["disk"] = {
            "total": round(disk.total / (1024 ** 3), 2),
            "used": round(disk.used / (1024 ** 3), 2),
            "free": round(disk.free / (1024 ** 3), 2),
            "percent": disk.percent,
        }
    except Exception as e:
        status["disk"] = {"error": str(e)}

    # --- Uptime ---
    try:
        boot = psutil.boot_time()
        elapsed = int(time.time() - boot)

        days, remainder = divmod(elapsed, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, secs = divmod(remainder, 60)
        human = f"{days}d {hours}h {minutes}m {secs}s"

        status["uptime"] = {
            "seconds": elapsed,
            "human_readable": human,
        }
    except Exception as e:
        status["uptime"] = {"error": str(e)}

    # --- OS Info ---
    try:
        uname = platform.uname()
        status["os"] = {
            "system": uname.system,
            "node": uname.node,
            "release": uname.release,
            "version": uname.version,
            "machine": uname.machine,
        }
    except Exception as e:
        status["os"] = {"error": str(e)}

    return status


def get_monitoring_report() -> dict:
    """
    Integration-level output consumed by the VIGIL backend aggregator.

    Shape (agreed team contract):
        {
            "hostname": str,
            "os": str,         # compact human-readable "<system> <release>"
            "status": dict,    # raw live metrics: cpu, memory, disk, uptime
        }

    Risk/health labels are NOT assigned here — the risk engine consumes
    `status` and decides.
    """
    full = get_system_status()

    try:
        hostname = platform.node() or socket.gethostname() or "unknown"
    except Exception:
        hostname = "unknown"

    os_info = full.get("os", {})
    if isinstance(os_info, dict) and "system" in os_info:
        os_str = f"{os_info.get('system', '')} {os_info.get('release', '')}".strip() or "unknown"
    else:
        os_str = "unknown"

    status = {k: v for k, v in full.items() if k != "os"}

    return {
        "hostname": hostname,
        "os": os_str,
        "status": status,
    }


if __name__ == "__main__":
    print(json.dumps(get_monitoring_report(), indent=2))
