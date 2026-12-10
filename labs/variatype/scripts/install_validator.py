#!/usr/bin/env python3
"""Font Validator Plugin Installer.

Allows typography operators to install validation plugins developed by
external designers. Plugins are expected to be simple Python modules.
"""
import os
import sys
import logging
from urllib.parse import urlparse
from setuptools.package_index import PackageIndex

PLUGIN_DIR = "/opt/font-tools/validators"
LOG_FILE = "/var/log/font-validator-install.log"

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)],
)

def is_valid_url(url):
    try:
        result = urlparse(url)
        return result.scheme in ("http", "https") and bool(result.netloc)
    except Exception:
        return False

def install_validator_plugin(plugin_url):
    os.makedirs(PLUGIN_DIR, mode=0o755, exist_ok=True)
    logging.info("Attempting to install plugin from: %s", plugin_url)
    index = PackageIndex()
    try:
        downloaded_path = index.download(plugin_url, PLUGIN_DIR)
        logging.info("Plugin installed at: %s", downloaded_path)
        print("[+] Plugin installed successfully.")
    except Exception as exc:
        logging.error("Failed to install plugin: %s", exc)
        print("[-] Error: %s" % exc)
        sys.exit(1)

def main():
    if len(sys.argv) != 2:
        print("Usage: sudo /opt/font-tools/install_validator.py <PLUGIN_URL>")
        sys.exit(1)
    plugin_url = sys.argv[1]
    if not is_valid_url(plugin_url):
        print("[-] Invalid URL. Must start with http:// or https://")
        sys.exit(1)
    if plugin_url.count("/") > 10:
        print("[-] Suspiciously long URL. Aborting.")
        sys.exit(1)
    install_validator_plugin(plugin_url)

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("[-] This script must be run as root (use sudo).")
        sys.exit(1)
    main()
