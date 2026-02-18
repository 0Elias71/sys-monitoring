"""
VIGIL System Monitoring Module

Collects real-time system metrics: CPU, memory, disk, uptime, and OS info.
Designed for the VIGIL security monitoring dashboard (Phase 1).
"""

import json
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


if __name__ == "__main__":
    result = get_system_status()
    print(json.dumps(result, indent=2))
