from pathlib import Path
import zipfile

def archive_submissions():
    source = Path("/var/www/portal/attachment_uploads")
    destination = Path("/var/backups/guardian-attachments.zip")
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in source.glob("*"):
            if item.is_file():
                archive.write(item, item.name)
    print("Attachment archive completed.")
