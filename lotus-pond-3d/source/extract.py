"""Turn the OpenStreetMap data into metres: data/osm-*.json -> data/scene.json.

x = east, z = south, and 0,0 is the Dragon and Tiger Pagodas.
"""
import json
import math
from pathlib import Path

DATA = Path(__file__).parent / 'data'

LAT, LON = 22.6805, 120.2925
METRES_PER_LAT = 111320
METRES_PER_LON = math.cos(math.radians(LAT)) * METRES_PER_LAT

LAKE = 2999045  # OpenStreetMap relation ids
BICYCLE_PATH = 17354382
KEEP_TAGS = ('name', 'building', 'building:part', 'building:levels', 'roof:shape',
             'building:colour', 'bridge', 'man_made', 'highway')


def load_json(name):
    return json.loads((DATA / f'{name}.json').read_text(encoding='utf-8'))


def to_metres(points):
    return [[round((p['lon'] - LON) * METRES_PER_LON, 1),
             round(-(p['lat'] - LAT) * METRES_PER_LAT, 1)] for p in points]


def main():
    parts = [{'id': e['id'],
              't': {k: v for k, v in e['tags'].items() if k in KEEP_TAGS},
              'g': to_metres(e['geometry'])}
             for e in load_json('osm-attractions')['elements'] if e['type'] == 'way']

    relations = {e['id']: e for e in load_json('osm-lake-and-path')['elements'] if e['type'] == 'relation'}

    def ways(relation):
        return [m for m in relations[relation]['members'] if m['type'] == 'way']

    scene = {'parts': parts,
             'rings': [(m['role'], to_metres(m['geometry'])) for m in ways(LAKE)],
             'path': [to_metres(m['geometry']) for m in ways(BICYCLE_PATH)]}
    text = json.dumps(scene, ensure_ascii=False, separators=(',', ':'))
    (DATA / 'scene.json').write_text(text, encoding='utf-8')
    print(len(parts), 'parts,', len(scene['rings']), 'lake pieces,', len(scene['path']), 'path pieces')


if __name__ == '__main__':
    main()
