#!/usr/bin/python3
"""Persistent target-local Chromium reviewer for IronPulse security reports."""
import json
import os
import stat
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

QUEUE = Path("/run/crossfit/queue")
READY = Path("/run/crossfit/reviewbot.ready")
LOG = Path("/var/log/crossfit/review.log")
BASE = "http://gym.trytopwn.test"


def log(message: str) -> None:
    with LOG.open("a", encoding="utf-8") as handle:
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + message
        handle.write(line + "\n")
        print(line, flush=True)


def main() -> None:
    os.environ.update({
        'HOME': '/var/lib/reviewbot',
        'USER': 'reviewbot',
        'LOGNAME': 'reviewbot',
        'XDG_CONFIG_HOME': '/var/lib/reviewbot/.config',
        'XDG_CACHE_HOME': '/var/lib/reviewbot/.cache',
    })
    Path('/var/lib/reviewbot/.config').mkdir(parents=True, exist_ok=True)
    Path('/var/lib/reviewbot/.cache').mkdir(parents=True, exist_ok=True)
    QUEUE.mkdir(parents=True, exist_ok=True)
    queue_stat = QUEUE.stat()
    log(f"identity uid={os.geteuid()} gid={os.getegid()} groups={os.getgroups()} queue_uid={queue_stat.st_uid} queue_gid={queue_stat.st_gid} queue_mode={oct(stat.S_IMODE(queue_stat.st_mode))} writable={os.access(QUEUE, os.W_OK | os.X_OK)}")
    probe = QUEUE / (".reviewbot-probe-" + str(os.getpid()))
    claimed_probe = probe.with_suffix(".claimed")
    probe.write_text("probe", encoding="utf-8")
    os.replace(probe, claimed_probe)
    claimed_probe.unlink()
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.page_load_strategy = "eager"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-background-networking")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-default-apps")
    options.add_argument("--no-first-run")
    options.add_argument("--window-size=1280,900")
    options.add_argument("--user-data-dir=/var/lib/reviewbot/profile")
    driver = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    driver.set_page_load_timeout(18)
    READY.write_text("ready\n", encoding="utf-8")
    log("local Chromium review process ready")

    try:
        while True:
            for item in sorted(QUEUE.glob("*.json")):
                claimed = item.with_suffix(".processing")
                try:
                    os.replace(item, claimed)
                except OSError as exc:
                    try:
                        queue_stat = QUEUE.stat()
                        item_stat = item.stat()
                        details = f"uid={os.geteuid()} gid={os.getegid()} groups={os.getgroups()} queue={queue_stat.st_uid}:{queue_stat.st_gid}:{oct(stat.S_IMODE(queue_stat.st_mode))} file={item_stat.st_uid}:{item_stat.st_gid}:{oct(stat.S_IMODE(item_stat.st_mode))} writable={os.access(QUEUE, os.W_OK | os.X_OK)}"
                    except OSError as stat_exc:
                        details = "stat_error=" + type(stat_exc).__name__
                    log("queue claim failed: " + type(exc).__name__ + ": " + str(exc) + " " + details)
                    continue
                try:
                    job = json.loads(claimed.read_text(encoding="utf-8"))
                    report_id = int(job["report_id"])
                    driver.get(BASE + "/security_threat/report.php?rid=" + str(report_id))
                    time.sleep(4)
                    log("reviewed report " + str(report_id))
                except Exception as exc:
                    log("review failed: " + type(exc).__name__ + ": " + str(exc)[:240])
                finally:
                    claimed.unlink(missing_ok=True)
            READY.write_text("ready\n", encoding="utf-8")
            time.sleep(1)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
