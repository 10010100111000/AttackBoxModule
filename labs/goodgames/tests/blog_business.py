#!/usr/bin/env python3
"""Normal, non-exploit Game Warrior article navigation and discussion smoke."""
import json
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:5000"

def get(path):
    with urllib.request.urlopen(BASE + path, timeout=12) as response:
        return response.read().decode("utf-8", "replace")

home = get("/")
assert 'href="single-blog.html"' in home
article = get("/single-blog.html")
assert 'action="/blog/comments"' in article
assert 'href="/signin"' in article and 'href="/join"' in article
assert 'id="comments"' in article
assert "blog-comments.js" in article
assert 'name="q"' in get("/categories.html")
categories = get("/categories.html")
assert 'href="single-blog.html">Suspendisse ut justo tem por, rutrum</a>' in categories
community = get("/community.html")
assert "Community Updates" in community
assert 'id="community-filter-select"' in community
assert 'value="all"' in community and 'value="attachments"' in community and 'value="text"' in community
main_js = get("/js/main.js")
assert "applyCommunityFilter" in main_js
contact = get("/contact.html")
assert 'id="map-canvas"' in contact and "js/map.js" in contact
map_js = get("/js/map.js")
assert "new google.maps.InfoWindow" in map_js and "Map preview is unavailable" in map_js


values = {
    "name": "Ordinary Reader",
    "email": "reader@example.invalid",
    "subject": "A great article",
    "message": "This was a useful review and I learned something new."
}
data = urllib.parse.urlencode(values).encode()
with urllib.request.urlopen(BASE + "/blog/comments", data=data, timeout=12) as response:
    assert response.status == 200
    assert "id=\"comments\"" in response.read().decode("utf-8", "replace")

comments = json.loads(get("/blog/comments"))["comments"]
assert any(row["name"] == values["name"] and row["message"] == values["message"] for row in comments)
assert all("email" not in row for row in comments)

values["email"] = "invalid-address"
bad_data = urllib.parse.urlencode(values).encode()
try:
    urllib.request.urlopen(BASE + "/blog/comments", data=bad_data, timeout=12)
    raise AssertionError("Invalid email accepted")
except urllib.error.HTTPError as error:
    assert error.code == 422
assert len(json.loads(get("/blog/comments"))["comments"]) == len(comments)
print("PASS: Game Warrior article links, live comments, stored data and invalid comment rejection")
