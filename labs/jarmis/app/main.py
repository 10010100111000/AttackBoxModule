import json
from pathlib import Path
from urllib.parse import urlparse
from typing import Optional, Union
from fastapi import APIRouter, FastAPI
from app.lib.jarm import get_jarm
from app.lib.getheader import get_header
from app.schemas import FetchJarm1, FetchJarm2, Jarm1, Jarm2, JarmSearchResults

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "jarms.json"
with DATA_FILE.open("r", encoding="utf-8") as handle:
    JARMS = json.load(handle)

description = """
Jarmis helps identify malicious TLS Services by checking JARM Signatures and Metadata.

## What is a jarm?
* 62 Character non-random fingerprint of an SSL Service.
* First 30 characters are Cipher and TLS Versions.
* Last 32 characters are truncated Sha256 Hash of extensions.

## Jarm Collisions
* The first 30 characters, it's the same SSL Configuration.
* The last 32 characters, it's the same server.
* Full collisions are possible. That is why this service also utilizes metadata when deconfliction is necessary.

Backend coded by ippsec
"""
app = FastAPI(title="Jarmis API", description=description, openapi_url="/openapi.json")
api_router = APIRouter()

@api_router.get("/api/v1/search/id/{jarm_id}", status_code=200, response_model=Union[Jarm2, Jarm1])
def search_id(jarm_id: int):
    result = [jarm for jarm in JARMS if jarm["id"] == jarm_id]
    if result:
        return result[0]
    return None

@api_router.get("/api/v1/search/signature/", status_code=200, response_model=JarmSearchResults)
def search_signature(keyword: Optional[str] = None, max_results: Optional[int] = 10):
    if not keyword:
        return {"results": JARMS[:max_results]}
    results = [jarm for jarm in JARMS if keyword.lower() in jarm["sig"].lower()]
    return {"results": results[:max_results]}

@api_router.get("/api/v1/fetch", status_code=200, response_model=Union[FetchJarm2, FetchJarm1])
def fetch_jarm(endpoint: str):
    if "//" not in endpoint:
        endpoint = "https://" + endpoint
    parsed = urlparse(endpoint)
    result = json.loads(get_jarm(parsed.netloc))
    matches = [item for item in JARMS if result["sig"] == item["sig"]]
    for item in matches:
        if item["ismalicious"] == "1":
            try:
                result["note"] = item.get("note", "") + "?"
                result["server"], result["ismalicious"] = get_header(parsed.netloc + parsed.path)
                if result["ismalicious"]:
                    result["note"] = item.get("note")
            except Exception:
                result["server"] = ""
                result["ismalicious"] = 0
    return result

app.include_router(api_router)
