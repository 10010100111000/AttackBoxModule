from __future__ import annotations

import hashlib
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
from neo4j.graph import Node, Path as Neo4jPath, Relationship
from starlette.middleware.sessions import SessionMiddleware


NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ["NEO4J_PASSWORD"]
SESSION_SECRET = os.environ["SESSION_SECRET"]
WEB_FLAG_FILE = Path(os.environ.get("WEB_FLAG_FILE", "/etc/graphasm/web.flag"))

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

app = FastAPI(
    title="Graph ASM",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    same_site="lax",
    https_only=False,
)


def run_cypher(query: str) -> list[dict[str, Any]]:
    with driver.session(database="neo4j") as session:
        result = session.run(query)
        return [record.data() for record in result]


def verify_credentials(username: str, password: str) -> bool:
    # Deliberately vulnerable: the username is concatenated into a Cypher
    # string literal. Keep this as the authentic login flaw for the Lab.
    query = (
        "MATCH (u:USER) -[:SECRET]-> (h:SHA1) "
        f"WHERE u.name = '{username}' return h.value as hash"
    )
    try:
        records = run_cypher(query)
    except Neo4jError as exc:
        # The original application exposes the generated statement in its
        # database error. Preserve that observable behavior for enumeration.
        raise ValueError(f"Invalid Cypher query: {query}: {exc}") from exc
    if not records:
        return False
    password_hash = hashlib.sha1(password.encode("utf-8")).hexdigest()
    return str(records[0].get("hash", "")) == password_hash


def serialize_value(value: Any) -> Any:
    if isinstance(value, Node):
        return {
            "_type": "node",
            "labels": sorted(value.labels),
            "properties": {key: serialize_value(item) for key, item in dict(value).items()},
        }
    if isinstance(value, Relationship):
        return {
            "_type": "relationship",
            "relationship": value.type,
            "start": value.start_node.element_id,
            "end": value.end_node.element_id,
            "properties": {key: serialize_value(item) for key, item in dict(value).items()},
        }
    if isinstance(value, Neo4jPath):
        return {
            "_type": "path",
            "nodes": [serialize_value(node) for node in value.nodes],
            "relationships": [serialize_value(rel) for rel in value.relationships],
        }
    if isinstance(value, dict):
        return {str(key): serialize_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [serialize_value(item) for item in value]
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def dashboard_graph() -> dict[str, Any]:
    with driver.session(database="neo4j") as session:
        node_rows = session.run(
            "MATCH (n) WHERE any(label IN labels(n) WHERE label IN " +
            "['DNS_NAME', 'IP_ADDRESS', 'SERVICE', 'TXT_RECORD', 'MAIL_SERVER', 'NAME_SERVER']) " +
            "RETURN elementId(n) AS id, labels(n) AS labels, properties(n) AS properties"
        ).data()
        edge_rows = session.run(
            "MATCH (source)-[r]->(target) "
            "WHERE any(label IN labels(source) WHERE label IN " +
            "['DNS_NAME', 'IP_ADDRESS', 'SERVICE', 'TXT_RECORD', 'MAIL_SERVER', 'NAME_SERVER']) "
            "AND any(label IN labels(target) WHERE label IN " +
            "['DNS_NAME', 'IP_ADDRESS', 'SERVICE', 'TXT_RECORD', 'MAIL_SERVER', 'NAME_SERVER']) "
            "RETURN elementId(source) AS source, type(r) AS relationship, elementId(target) AS target"
        ).data()

    slots = {
        "DNS_NAME": [(150, 68), (530, 68)],
        "IP_ADDRESS": [(150, 228), (530, 228)],
        "SERVICE": [(55, 150), (625, 150), (275, 276), (405, 276)],
        "TXT_RECORD": [(335, 45)],
        "MAIL_SERVER": [(335, 150)],
        "NAME_SERVER": [(335, 245)],
    }
    indexes: dict[str, int] = {}
    nodes: list[dict[str, Any]] = []
    positions: dict[str, tuple[int, int]] = {}

    for row in node_rows:
        labels = row.get("labels") or []
        kind = next((label for label in (
            "DNS_NAME", "IP_ADDRESS", "SERVICE", "TXT_RECORD", "MAIL_SERVER", "NAME_SERVER"
        ) if label in labels), "RECORD")
        options = slots.get(kind, [(335, 150)])
        index = indexes.get(kind, 0)
        indexes[kind] = index + 1
        x, y = options[index % len(options)]
        props = row.get("properties") or {}
        label = str(props.get("name") or props.get("data") or kind)
        node = {
            "id": str(row["id"]),
            "label": label,
            "kind": "domain" if kind == "DNS_NAME" else (
                "ip" if kind == "IP_ADDRESS" else (
                    "service" if kind == "SERVICE" else "record"
                )
            ),
            "x": x,
            "y": y,
        }
        nodes.append(node)
        positions[node["id"]] = (x, y)

    edges: list[dict[str, Any]] = []
    for row in edge_rows:
        source = str(row["source"])
        target = str(row["target"])
        if source not in positions or target not in positions:
            continue
        x1, y1 = positions[source]
        x2, y2 = positions[target]
        edges.append({
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "relationship": str(row["relationship"]),
        })

    kinds = {
        label: sum(1 for row in node_rows if label in (row.get("labels") or []))
        for label in ("DNS_NAME", "IP_ADDRESS", "SERVICE")
    }
    return {
        "nodes": nodes,
        "edges": edges,
        "asset_count": len(nodes),
        "dns_count": kinds["DNS_NAME"],
        "ip_count": kinds["IP_ADDRESS"],
        "service_count": kinds["SERVICE"],
        "relationship_count": len(edges),
    }


def require_login(request: Request) -> None:
    if request.session.get("authenticated") is not True:
        raise HTTPException(status_code=401, detail="Authentication required")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    with driver.session(database="neo4j") as session:
        session.run("RETURN 1").consume()
        procedure = session.run(
            "SHOW PROCEDURES YIELD name WHERE name = $name RETURN count(*) AS count",
            name="custom.getUrlStatusCode",
        ).single()
        if procedure is None or procedure["count"] != 1:
            raise HTTPException(status_code=503, detail="Graph extension is not registered")
    return {"status": "ok"}


@app.get("/demo", response_class=HTMLResponse)
def dashboard(request: Request):
    if request.session.get("authenticated") is not True:
        return RedirectResponse("/login", status_code=303)
    try:
        web_flag = WEB_FLAG_FILE.read_text(encoding="utf-8").strip()
        graph = dashboard_graph()
    except (OSError, Neo4jError):
        raise HTTPException(status_code=503, detail="Workspace data is temporarily unavailable")
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "request": request,
            "display_name": request.session.get("display_name", "Graph Analyst"),
            "web_flag": web_flag,
            **graph,
        },
    )


@app.post("/api/auth")
async def authenticate(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid login request")
    username = str(payload.get("username", ""))[:512]
    password = str(payload.get("password", ""))[:512]
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required")
    try:
        valid = verify_credentials(username, password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Neo4jError as exc:
        raise HTTPException(status_code=400, detail=f"Database query failed: {exc}")
    except Exception:
        raise HTTPException(status_code=503, detail="Authentication service unavailable")
    if not valid:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    request.session.clear()
    request.session["authenticated"] = True
    request.session["display_name"] = "Graph Analyst"
    return JSONResponse({"ok": True, "redirect": "/demo"})


@app.post("/api/cypher")
async def execute_query(request: Request) -> JSONResponse:
    require_login(request)
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid query request")
    query = str(payload.get("query", ""))
    if not query.strip() or len(query) > 12000:
        raise HTTPException(status_code=400, detail="Query is empty or too long")
    try:
        rows = run_cypher(query)
    except Neo4jError as exc:
        raise HTTPException(status_code=400, detail=f"Cypher query failed: {exc}")
    except Exception:
        raise HTTPException(status_code=503, detail="Graph query service unavailable")
    return JSONResponse({"rows": serialize_value(rows), "count": len(rows)})


@app.post("/api/logout")
async def logout(request: Request) -> JSONResponse:
    request.session.clear()
    return JSONResponse({"ok": True, "redirect": "/login"})


@app.get("/logout")
def logout_page(request: Request) -> RedirectResponse:
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@app.on_event("shutdown")
def shutdown() -> None:
    driver.close()
