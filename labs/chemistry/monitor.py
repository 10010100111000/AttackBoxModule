import subprocess
from pathlib import Path

import aiohttp_jinja2
import jinja2
from aiohttp import web

BASE = Path(__file__).resolve().parent
app = web.Application()
aiohttp_jinja2.setup(app, loader=jinja2.FileSystemLoader(str(BASE / "templates")))


async def index(request):
    data = {
        "cpu": "Normal",
        "memory": "Normal",
        "disk": "Normal",
        "uptime": "Monitoring active",
    }
    return aiohttp_jinja2.render_template("index.html", request, data)


async def list_services(request):
    result = subprocess.check_output(["service", "--status-all"], stderr=subprocess.STDOUT)
    return web.json_response({"services": result.decode("utf-8", errors="replace").splitlines()})


async def service_unavailable(request):
    return web.json_response({"message": "Service control is not available from this dashboard."}, status=200)


app.router.add_get("/", index)
app.router.add_get("/list_services", list_services)
app.router.add_get("/start_service", service_unavailable)
app.router.add_get("/stop_service", service_unavailable)
# Intentionally vulnerable historical route: the upstream Chemistry monitor used
# aiohttp 3.9.1 and follow_symlinks=True (CVE-2024-23334).
app.router.add_static("/assets/", path=str(BASE / "static"), follow_symlinks=True)


if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=8080)
