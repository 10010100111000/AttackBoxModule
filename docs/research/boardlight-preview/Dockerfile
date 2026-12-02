FROM dolibarr/dolibarr:24.0.4
RUN apt-get update && apt-get install -y --no-install-recommends mariadb-server tini && rm -rf /var/lib/apt/lists/*
COPY entrypoint.sh /usr/local/bin/boardlight-entrypoint
RUN chmod 0755 /usr/local/bin/boardlight-entrypoint
ENV DOLI_DB_HOST=127.0.0.1 DOLI_DB_NAME=dolibarr DOLI_DB_USER=dolibarr DOLI_PROD=1 DOLI_INIT_DEMO=0 DOLI_COMPANY_NAME="BoardLight Demo" DOLI_COMPANY_COUNTRYCODE=US DOLI_ENABLE_MODULES=Societe,Product,Commande,Facture,Stock
HEALTHCHECK --interval=10s --timeout=5s --start-period=180s --retries=12 CMD mariadb-admin ping --socket=/run/mysqld/mysqld.sock --silent && curl -fsS --max-time 3 http://127.0.0.1/ >/dev/null || exit 1
ENTRYPOINT ["/usr/bin/tini","--","/usr/local/bin/boardlight-entrypoint"]
CMD ["apache2-foreground"]
