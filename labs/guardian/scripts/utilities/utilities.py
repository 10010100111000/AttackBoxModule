#!/usr/bin/env python3
import getpass
import sys

# Keep the writable utility-module boundary deterministic: always load the
# current source file and do not leave bytecode artifacts in the shared folder.
sys.dont_write_bytecode = True

from utils import attachments, db, logs, status

def main():
    if len(sys.argv) != 2:
        print("Usage: utilities.py [system-status|backup-db|zip-attachments|collect-logs]")
        return 1
    action = sys.argv[1]
    if action == "system-status":
        status.show_status()
        return 0
    if getpass.getuser() != "mark":
        print("This operation is restricted to mark.")
        return 1
    if action == "backup-db":
        db.backup_database()
    elif action == "zip-attachments":
        attachments.archive_submissions()
    elif action == "collect-logs":
        logs.collect()
    else:
        print("Unknown operation.")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
