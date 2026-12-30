"""Saves the national roads layer as images/roads.png so the story loads quickly.

Run once, then rebuild:  python fetch_roads.py && python build_story.py
The SNIT server is slow; allow a few minutes. Needs only the standard library.
"""
import shutil
import urllib.parse
import urllib.request

from build_story import ROADS_BOUNDS, ROADS_IMAGE, mercator, wms_url, line

west, south, east, north = ROADS_BOUNDS
x0, y0 = mercator(west, south)
x1, y1 = mercator(east, north)
width = 3000
height = round(width * (y1 - y0) / (x1 - x0))
url = wms_url("IGN_25", "transporteterrestre_25k", line("#8d5a99", 1)) + "&" + urllib.parse.urlencode({
    "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "FORMAT": "image/png",
    "TRANSPARENT": "true", "LAYERS": "IGN_25:transporteterrestre_25k", "STYLES": "",
    "WIDTH": width, "HEIGHT": height, "CRS": "EPSG:3857", "BBOX": f"{x0},{y0},{x1},{y1}"})
print("Requesting roads from SNIT...")
with urllib.request.urlopen(url, timeout=900) as reply:
    if reply.headers.get_content_type() != "image/png":
        raise SystemExit("SNIT did not return an image:\n" + reply.read(800).decode(errors="replace"))
    with open(ROADS_IMAGE, "wb") as out:
        shutil.copyfileobj(reply, out)
print("Saved", ROADS_IMAGE)
