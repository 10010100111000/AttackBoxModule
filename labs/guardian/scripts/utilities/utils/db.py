import subprocess

def backup_database():
    subprocess.run(["/usr/local/mysql/bin/mysqldump", "-uroot", "-pGu4rd14n_un1_1s_th3_b3st", "guardiandb", "-r", "/var/backups/guardian.sql"], check=True)
    print("Database backup completed.")
