# The Geography of Absence

A JupyterGIS story map: `geography-of-absence.jGIS` (12 sections, scroll to move through them).

## Open it locally

    pip install jupyterlab jupytergis
    jupyter lab

Open `geography-of-absence.jGIS`. Keep `data/` and `images/` beside it.

## Publish on notebook.link

1. Push the contents of this folder, including the hidden `.nblink/` folder, to the root of a public GitHub repository.
2. Open `https://notebook.link/github/<user>/<repo>/lab/?path=geography-of-absence.jGIS`

## Make the roads load quickly

Roads come live from SNIT, which can take 30 seconds or more. To save them once as an image:

    python fetch_roads.py
    python build_story.py

## Edit

Use the Story Editor in JupyterGIS, or change `build_story.py` and run it. Running it overwrites edits made in JupyterGIS.

## Layers

| Layer | Source |
| --- | --- |
| Peatlands | `CostaRica_PeatlandMap.zip`, [Zenodo](https://zenodo.org/records/14194723) |
| Indigenous Territories | `Costa_Rica_indigenous_territories.geojson`, Global Forest Watch; outlines simplified to about 20 m |
| Hawksbill turtles | `Turtles_Tortuguero.csv`, [Purdue](https://purr.purdue.edu/publications/4740/1); tracks of 3 turtles, 2000 and 2014-2016 |
| Schools, Roads, Maritime boundaries | Live from [SNIT](https://www.snitcr.go.cr/), the same layers as `Limon.qgz` |
| Schools in Limón | `schools.csv`, OpenStreetMap; hidden, a backup if SNIT is down |
| Callouts | Traced from the circles drawn on the Miro board; approximate |
