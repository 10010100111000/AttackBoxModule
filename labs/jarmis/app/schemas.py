from pydantic import BaseModel
from typing import Optional, Sequence, Union

class Jarm1(BaseModel):
    id: int
    sig: str
    ismalicious: Optional[bool]
    endpoint: str
    note: Optional[str]

class Jarm2(Jarm1):
    server: Optional[str] = ""

class FetchJarm1(BaseModel):
    sig: str
    endpoint: str
    note: str

class FetchJarm2(BaseModel):
    sig: str
    ismalicious: bool
    endpoint: str
    note: Optional[str]
    server: Optional[str]

class JarmSearchResults(BaseModel):
    results: Sequence[Union[Jarm2, Jarm1]]
