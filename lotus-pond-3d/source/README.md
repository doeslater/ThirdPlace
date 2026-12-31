# Lotus Pond in 3D: map scripts

These scripts made the map data inside `index.html`, one folder up. **You don't need them to open or edit the page.** Use them only to change the map or the signs.

## How to use them

You need Python 3 and nothing else. Keep this folder inside `lotus-pond-3d`. From the folder above that, run:

```
cd lotus-pond-3d/source
python3 extract.py
python3 build.py
```

Then refresh the page in the browser. `build.py` replaces only the map data at the end of `index.html`, so your design changes stay.

If the page is somewhere else, give its path: `python3 build.py /path/to/index.html`

## Common changes

| To | Do this |
| --- | --- |
| Show signs for places further away | Raise `SIGN_RANGE` in `build.py` (metres from the path), then run `build.py` |
| Remove a sign | Add a line like `found.pop('Kaohsiung American School', None)` in `signs()` in `build.py`, with the article's title, then run `build.py` |
| Change the Chinese text | Edit `TEXT`, `SIGN_TEXT` and the two `about-zh` templates in `index.html`. New signs keep their Wikipedia text until you add them to `SIGN_TEXT` |
| Add an article to the list without a sign | Add it to `LIST_ONLY` in `index.html` |
| Use newer map data | Replace the `data/osm-*.json` files, then run both scripts |
| Use newer articles | Replace the `data/wikipedia-*.json` files, then run `build.py` |

The scripts don't download anything. New data files need the same format as the ones here: OpenStreetMap from the Overpass API with `out geom`, and Wikipedia from its `geosearch` API. The attractions are found by their OpenStreetMap id numbers, listed in `places()` in `build.py`.

## Files

| File | What |
| --- | --- |
| `extract.py` | Turns latitude and longitude into metres: `data/osm-*.json` to `data/scene.json` |
| `build.py` | Joins the path, chooses the signs and puts the data into `index.html` |
| `data/osm-*.json` | Map data from OpenStreetMap, December 2026 |
| `data/wikipedia-*.json` | Wikipedia articles with a location near the lake, December 2026 |
| `data/scene.json` | Made by `extract.py` |

## Licences

- **Scripts:** MIT, the same as the page.
- **`data/osm-*.json` and `data/scene.json`:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
- **`data/wikipedia-*.json`:** from Wikipedia, by its contributors, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
