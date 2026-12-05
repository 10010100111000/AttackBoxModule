#!/usr/bin/env python3
"""Idempotently seed the Graph ASM asset graph in the real Neo4j database."""
from __future__ import annotations

import hashlib
import os

from neo4j import GraphDatabase


URI = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
USER = os.environ.get("NEO4J_USER", "neo4j")
PASSWORD = os.environ["NEO4J_PASSWORD"]
DEMO_USERNAME = "analyst"
DEMO_PASSWORD = "gr4ph_4sm_d3m0_2025"
DEMO_HASH = hashlib.sha1(DEMO_PASSWORD.encode("utf-8")).hexdigest()


def main() -> None:
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    try:
        with driver.session(database="neo4j") as session:
            session.run(
                """
                MERGE (u:USER {name: $username})
                MERGE (h:SHA1 {value: $password_hash})
                MERGE (u)-[:SECRET]->(h)
                """,
                username=DEMO_USERNAME,
                password_hash=DEMO_HASH,
            ).consume()

            session.run(
                """
                MERGE (web:DNS_NAME {name: 'graphasm.test'})
                SET web.data = 'http://127.0.0.1/', web.scope_distance = 0, web.kind = 'domain'
                MERGE (mail:DNS_NAME {name: 'mail.test'})
                SET mail.data = 'http://127.0.0.1/about', mail.scope_distance = 0, mail.kind = 'domain'

                MERGE (web_ip:IP_ADDRESS {data: '10.10.10.10'})
                MERGE (mail_ip:IP_ADDRESS {data: '10.10.10.20'})

                MERGE (https:SERVICE {name: 'HTTPS', port: 443, protocol: 'tcp'})
                MERGE (smtp:SERVICE {name: 'SMTP', port: 25, protocol: 'tcp'})
                MERGE (ssh:SERVICE {name: 'SSH', port: 22, protocol: 'tcp'})
                MERGE (dns:SERVICE {name: 'DNS', port: 53, protocol: 'udp'})

                MERGE (web)-[:RESOLVES_TO]->(web_ip)
                MERGE (mail)-[:RESOLVES_TO]->(mail_ip)
                MERGE (web)-[:EXPOSES]->(https)
                MERGE (mail)-[:EXPOSES]->(smtp)
                MERGE (web_ip)-[:RUNS]->(ssh)
                MERGE (mail_ip)-[:RUNS]->(dns)

                MERGE (txt:TXT_RECORD {data: 'v=spf1 -all'})
                MERGE (mx:MAIL_SERVER {data: 'mail.test'})
                MERGE (ns:NAME_SERVER {data: 'ns1.graphasm.test'})
                MERGE (web)-[:TXT]->(txt)
                MERGE (mail)-[:MX]->(mx)
                MERGE (web)-[:NS]->(ns)
                """,
            ).consume()
    finally:
        driver.close()


if __name__ == "__main__":
    main()
