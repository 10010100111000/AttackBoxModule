To deploy Conversor, extract the source archive and install Flask.

```sh
tar -xvf source_code.tar.gz
pip3 install flask
python3 app.py
```

You can also run the application with Apache using app.wsgi.

To remove uploaded files older than 60 minutes, add this line to /etc/crontab:

```cron
* * * * * www-data for f in /var/www/conversor.htb/scripts/*.py; do python3 "$f"; done
```
