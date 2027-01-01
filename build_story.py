"""Builds geography-of-absence.jGIS from the text, layers and photos in this folder.

Edit the text or views below, then run:  python build_story.py
Only the Python standard library is needed.
"""
import json
import math
import os
import uuid
from urllib.parse import quote

OUT = "geography-of-absence.jGIS"
SNIT = "https://geos.snitcr.go.cr/be"
ROADS_IMAGE = "images/roads.png"  # made by fetch_roads.py; the live layer is used without it
ROADS_BOUNDS = (-86.0, 8.0, -82.5, 11.3)  # west, south, east, north
NS = uuid.UUID("5d0c1c1e-0000-4000-8000-000000000001")
uid = lambda s: str(uuid.uuid5(NS, s))

layers, sources, tree = {}, {}, []


# ---------------------------------------------------------------- map layers
def add(name, kind, source_type, source_params, visible=False, opacity=1.0, style=None):
    sid, lid = uid("source:" + name), uid("layer:" + name)
    sources[sid] = {"name": name + " Source", "type": source_type, "parameters": source_params}
    params = {"source": sid, "opacity": opacity}
    if style:
        params["symbologyState"] = {"layers": [{"id": uid("style:" + name), "rules": [
            {"id": uid("rule:" + name), "mappings": style}]}]}
    layers[lid] = {"name": name, "type": kind, "visible": visible, "parameters": params}
    tree.append(lid)


def rgba(enc, *v):
    return {"encodings": [enc], "scale": {"scheme": "constant_rgba", "params": {"value": list(v)}}}


def num(enc, v):
    return {"encodings": [enc], "scale": {"scheme": "constant_num", "params": {"value": v}}}


def polygon(fill, stroke, width):
    return [rgba("fill-color", *fill), rgba("stroke-color", *stroke), num("stroke-width", width)]


def point(fill, stroke, radius, width):
    return [rgba("circle-fill-color", *fill), rgba("circle-stroke-color", *stroke),
            num("circle-radius", radius), num("circle-stroke-width", width)]


def geojson(name, path, style, opacity=1.0):
    add(name, "VectorLayer", "GeoJSONSource", {"path": path}, opacity=opacity, style=style)


def basemap(name, service):
    add(name, "RasterLayer", "RasterSource", {
        "url": f"https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/{service}/MapServer/tile/{{z}}/{{y}}/{{x}}",
        "minZoom": 0, "maxZoom": 16, "attribution": "Esri, HERE, Garmin, OpenStreetMap contributors",
        "provider": "Esri", "urlParameters": {}}, visible=True)


def wms_url(workspace, layer, symbolizer, cql=None):
    """WMS address of a live SNIT layer, drawn in our own style through SLD_BODY."""
    sld = ('<StyledLayerDescriptor version="1.0.0"><NamedLayer><Name>' + f"{workspace}:{layer}" +
           "</Name><UserStyle><FeatureTypeStyle><Rule>" + symbolizer +
           "</Rule></FeatureTypeStyle></UserStyle></NamedLayer></StyledLayerDescriptor>")
    url = f"{SNIT}/{workspace}/wms?SLD_BODY={quote(sld, safe='')}"
    return url + ("&CQL_FILTER=" + quote(cql, safe="") if cql else "")


def snit(name, workspace, layer, symbolizer, cql=None):
    add(name, "RasterLayer", "WmsTileSource",
        {"url": wms_url(workspace, layer, symbolizer, cql), "params": {"layers": f"{workspace}:{layer}"},
         "attribution": "SNIT / IGN Costa Rica"})


def line(color, width):
    return (f'<LineSymbolizer><Stroke><CssParameter name="stroke">{color}</CssParameter>'
            f'<CssParameter name="stroke-width">{width}</CssParameter></Stroke></LineSymbolizer>')


DOT = ('<PointSymbolizer><Graphic><Mark><WellKnownName>circle</WellKnownName>'
       '<Fill><CssParameter name="fill">#d46869</CssParameter></Fill>'
       '<Stroke><CssParameter name="stroke">#232323</CssParameter>'
       '<CssParameter name="stroke-width">0.5</CssParameter></Stroke></Mark>'
       "<Size>6</Size></Graphic></PointSymbolizer>")

# Bottom to top. Colours come from Limon.qgz.
basemap("Light basemap", "World_Light_Gray_Base")
basemap("Place names", "World_Light_Gray_Reference")
if os.path.exists(ROADS_IMAGE):
    w, s, e, n = ROADS_BOUNDS
    add("Roads", "ImageLayer", "ImageSource",
        {"path": ROADS_IMAGE, "coordinates": [[w, n], [e, n], [e, s], [w, s]]})
else:
    snit("Roads", "IGN_25", "transporteterrestre_25k", line("#8d5a99", 0.8))
geojson("Peatlands", "data/peatlands.geojson",
        polygon((61, 91, 38, 1), (35, 35, 35, 1), 0.8), opacity=0.8)
geojson("Indigenous Territories", "data/indigenous_territories.geojson",
        polygon((55, 126, 184, 0.3), (55, 126, 184, 1), 1.8))
snit("Schools", "IGN_25", "edificacionesprominentes_25k", DOT, cql="nom_objeto='CENTRO EDUCATIVO'")
geojson("Schools in Limón (OpenStreetMap)", "data/schools_limon.geojson",
        point((212, 104, 105, 1), (35, 35, 35, 1), 3, 0.5))
snit("Maritime boundaries", "IGN_SIGI_BASE_CO", "limite_internacional_maritimo", line("#868686", 2))
geojson("Hawksbill turtles", "data/turtles.geojson",
        point((27, 94, 32, 0.85), (255, 255, 255, 0.9), 4, 0.8))
geojson("Callout: Limón", "data/callout_limon.geojson",
        polygon((200, 30, 30, 0), (200, 30, 30, 1), 2.5))
geojson("Callout: northern coast", "data/callout_caribbean.geojson",
        polygon((60, 160, 90, 0), (60, 160, 90, 1), 2))

# ------------------------------------------------------------- story segments
R = 6378137
segments = []


def mercator(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def segment(name, markdown, view, show=(), mode="map", align="start", width="32%"):
    lon, lat, zoom = view
    x, y = mercator(lon, lat)
    half = 156543.03392804097 / 2**zoom * 600
    sid = uid("segment:" + name)
    layers[sid] = {"name": name, "type": "StorySegmentLayer", "visible": True, "parameters": {
        "zoom": zoom, "extent": [x - half, y - half, x + half, y + half],
        "transition": {"type": "smooth", "time": 1.5},
        "content": {"contentMode": mode, "paneAlignment": align, "panelWidth": width,
                    "markdown": markdown.strip()},
        "layerOverride": [{"targetLayer": uid("layer:" + s), "visible": True, "opacity":
                           layers[uid("layer:" + s)]["parameters"]["opacity"]} for s in show]}}
    segments.append(sid)


def video(vid, title):
    url = f"https://www.youtube.com/watch?v={vid}"
    return f"[![{title}](https://i.ytimg.com/vi/{vid}/hqdefault.jpg)]({url})\n\n[▶ {title}]({url})"


def song(vid, title, caption, image, alt):
    """One column of the "Pick a soundtrack" section."""
    url = f"https://www.youtube.com/watch?v={vid}"
    return ('<td style="width: 50%; border: none; background: transparent; vertical-align: top; '
            'text-align: center; white-space: normal">'
            f'<a href="{url}"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{title}"></a>'
            f'<p><a href="{url}">▶ {title}</a></p><p><em>{caption}</em></p><img src="{image}" alt="{alt}"></td>')


SOUNDTRACKS = "\n".join([
    '<table style="width: 100%; border: none"><tbody><tr style="background: transparent">',
    song("9FaxlPvgBMQ", "Zancudo",
         "Tells the story of having to deal with the mosquitos that carried dengue when building the railroad.",
         "images/railroad.jpg", "Workers building the railroad"),
    song("OgLiGBjv0FE", "Cabin In The Wata",
         "Tells the story of the people who built cabins in the water due to being pushed out to create the national park.",
         "images/beach.jpg", "Wooden posts standing in the sea off a beach"),
    "</tr></tbody></table>"])

COUNTRY = (-84.3, 9.75, 8.2)
NORTH_COAST = (-83.6, 10.4, 9.0)
LIMON = (-83.2, 9.95, 9.6)

segment("Start Here", f"""
# The Geography of Absence: State Underinvestment and Environmental Justice in Caribbean Costa Rica

My project asks how state underinvestment is distributed along Costa Rica’s Caribbean coast and how that geography of neglect relates to the environmental and security burdens placed on the region’s Afro-Caribbean and Indigenous communities. Typically, this coast is only made visible through what outside institutions and outsiders can gain from it - as a conservation zone, as a region for good food and good times, and most recently, as an excellent zone for drug trafficking. My project intends to reverse that attention and instead look at where the state is absent, where communities have suffered years of neglect, and make visible the factors that contributed to the current state of the region.

## *Pick a soundtrack*

{SOUNDTRACKS}
""", COUNTRY, mode="markdown")

segment("Peatland", """
*The Environment*

**Healthy peatlands support many unique, endemic and threatened species, help filter drinking water and lessen flood risks by acting like a sponge.**
""", COUNTRY, ["Peatlands"])

segment("Indigenous", """
*The Environment*

**Twelve ethnic groups exist, although only six languages have survived and are now encouraged by government legislation that allows for bilingual education. The two largest groups are the Cabecares and the Bribris. Compared to the rest of the society the indigenous population generally lacks access to schools, health care, electricity and drinking water.**
""", COUNTRY, ["Peatlands", "Indigenous Territories"])

segment("Turtles", """
*The Environment*

**Beyond local consumption, sea turtle eggs are trafficked by organized crime networks. For individuals in impoverished coastal regions, poaching offers a source of income.**
""", NORTH_COAST, ["Peatlands", "Indigenous Territories", "Hawksbill turtles"])

segment("Maritime", """
*The Environment*

**“Put U.S. military bases in Limón, Puntarenas, and Guanacaste, and take those drug lords away,”**

Traffickers utilize speedboats ("go-fast" vessels) and semi-submersibles to ferry cocaine and marijuana from Colombia's Caribbean coast up to remote, unpatrolled beach landing zones around the southern Caribbean region of Costa Rica (especially Cahuita).
""", (-83.7, 9.95, 8.2), ["Peatlands", "Indigenous Territories", "Hawksbill turtles",
                          "Maritime boundaries", "Callout: Limón"])

segment("Roots of Limón", f"""
## Roots of Limón

{video("J9S-o8THfNY", "Roots of Limón: Afro-Caribbean Voices")}
""", LIMON, mode="markdown")

segment("Schooling", """
*Lived Experience*

**"Years of budget cuts have left some gaps with schools and regions of the country have a highly variable quality of education. Hundreds of “single teacher elementary schools” still exist in rural areas."**
""", COUNTRY, ["Indigenous Territories", "Schools", "Callout: northern coast"])

segment("Roads", """
*Lived Experience*

**1 highway connects the Caribbean region with the rest of the country.**

**However, landslides due to heavy rains frequently close off that sole highway. Local roads also pose risks during the rainy season.**
""", COUNTRY, ["Roads", "Peatlands", "Indigenous Territories", "Callout: Limón"])

segment("Homes", """
## Lived Experience: Homes

**Due to the heavy rains, homes were often built on stilts. However, these became costly and increased poverty has resulted in homes built on low lying land.**

![A weathered two-storey wooden house raised on short posts](images/house.jpg)
""", LIMON, mode="markdown")

segment("Present Day: Flooding", f"""
*Lived Experience*

{video("G1l_FOXCLAk", "Inundaciones golpean a la provincia de Limón")}
""", LIMON, ["Roads", "Peatlands", "Indigenous Territories", "Callout: Limón"])

segment("Resilience", f"""
# *And still...joy persists*

{video("Hpgn3HDIJyw", "NOWHERE LIKE LIMON... ( LENKY )")}

[Photos on Instagram](https://www.instagram.com/p/DcHngALDd5s/)
""", LIMON, mode="markdown")

segment("Resources", """
## Resources

- [A probabilistic map of Costa Rican peatlands](https://zenodo.org/records/14194723)
- [Inter-nesting area use, migratory routes, and foraging grounds for hawksbill turtles](https://purr.purdue.edu/publications/4740/1)
- [SISTEMA NACIONAL DE INFORMACIÓN TERRITORIAL](https://www.snitcr.go.cr/)
- [Indigenous territories](https://data.globalforestwatch.org/datasets/39a2cb050364414ab9c01fe0f5be9d0d_5/explore?location=9.470663%2C-84.087593%2C8)
""", COUNTRY, mode="markdown")

x, y = mercator(*COUNTRY[:2])
json.dump({
    "schemaVersion": "0.6.0",  # JupyterGIS 0.16; newer releases upgrade it on opening
    "layers": layers, "sources": sources, "layerTree": tree + segments,
    "stories": {uid("story"): {"title": "The Geography of Absence", "storyType": "Vertical Scroll",
                               "storySegments": segments, "showGradient": False,
                               "markdownSegmentGap": True}},
    "options": {"latitude": COUNTRY[1], "longitude": COUNTRY[0], "zoom": COUNTRY[2], "bearing": 0, "pitch": 0,
                "projection": "EPSG:3857", "extent": [x - 4e5, y - 3e5, x + 4e5, y + 3e5]},
    "viewState": {}, "annotations": {}, "presets": {}, "metadata": {},
}, open(OUT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"{OUT}: {len(tree)} layers, {len(segments)} segments")
