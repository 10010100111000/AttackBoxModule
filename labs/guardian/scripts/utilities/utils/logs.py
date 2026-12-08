from pathlib import Path
import zipfile

def collect():
    destination = Path("/var/backups/guardian-logs.zip")
    sources = [Path("/var/log/apache2/access.log"), Path("/var/log/apache2/error.log")]
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in sources:
            if item.exists():
                archive.write(item, item.name)
    print("Log collection completed.")
