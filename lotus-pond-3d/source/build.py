"""Put fresh map data into the page. Only the data at the end of index.html changes.

Usage: python3 build.py [path to index.html]
"""
import json
import math
import sys
from pathlib import Path

from extract import LAT, LON, METRES_PER_LAT, METRES_PER_LON, load_json as load

PAGE = Path(__file__).parent.parent / 'index.html'
START = '<script type="application/json" id="map-data">\n'
END = '\n</script>'

SIGN_RANGE = 300  # metres from the path; places further away get no sign


def centre(shape):
    xs, zs = zip(*shape)
    return {'x': round((min(xs) + max(xs)) / 2, 1), 'z': round((min(zs) + max(zs)) / 2, 1)}


def length(line):
    return sum(math.dist(a, b) for a, b in zip(line, line[1:]))


def join(pieces):
    """Join loose pieces into one line, always taking the nearest end next."""
    line, rest = pieces[0][:], pieces[1:]
    while rest:
        _, i, end = min((math.dist(line[-1], piece[end]), i, end)
                        for i, piece in enumerate(rest) for end in (0, -1))
        piece = rest.pop(i)
        if end == -1:
            piece = piece[::-1]
        line += piece[1:] if math.dist(line[-1], piece[0]) < .2 else piece
    return line[:-1] if math.dist(line[0], line[-1]) < .2 else line


def thin_out(line, gap=3):
    """Drop points that are closer than `gap` metres to the one before."""
    kept = [line[0]]
    for p in line[1:]:
        if math.dist(p, kept[-1]) > gap:
            kept.append(p)
    return kept


def is_walkway(part):
    tags = part['t']
    return ('bridge' in tags or 'man_made' in tags or 'highway' in tags) \
        and 'building' not in tags and 'name' not in tags


def is_bridge(part):
    tags = part['t']
    return is_walkway(part) and ('bridge' in tags or 'man_made' in tags) \
        and tags.get('highway') != 'steps' and length(part['g']) > 4


def places(shape):
    """The attractions, by their OpenStreetMap ids."""
    return {
        'dragon': centre(shape[1263192656]),
        'tiger': centre(shape[1263192657]),
        'dragonBase': shape[1263192655],
        'tigerBase': shape[1263192658],
        'spring': [centre(shape[1263362863]), centre(shape[1263362864])],
        'wuli': centre(shape[1263207225]),
        'wuliBase': shape[81161403],
        'north': centre(shape[1271157138]),
        'small': [centre(shape[584390178]), centre(shape[584390179])],
        'court': shape[853995575],
        'main': shape[546615832],
        'gates': [shape[546615833], shape[546615835]],
        'wings': [shape[546615834], shape[546615836]],
        'chiming': shape[93480357],
    }


def signs(path):
    """One sign for each place with a Wikipedia article, in English, Chinese or both."""
    found = {}
    for lang in ('en', 'zh'):
        for page in load(f'wikipedia-{lang}')['query']['pages']:
            title, url = page['title'], page['fullurl']
            other = next((link['title'] for link in page.get('langlinks', [])), None)
            key = title if lang == 'en' else other or title
            if key in found:
                found[key]['zhUrl'] = url
                continue
            spot = page['coordinates'][0]
            sign = {lang: title, lang + 'Url': url,
                    'x': round((spot['lon'] - LON) * METRES_PER_LON, 1),
                    'z': round(-(spot['lat'] - LAT) * METRES_PER_LAT, 1)}
            if lang == 'en':
                sign['what'] = page.get('description', '')
                if other:
                    sign['zh'] = other
            found[key] = sign

    # Areas have no single spot. The school's two articles disagree about where it is.
    for key in ('Lotus Pond, Kaohsiung', 'Zuoying District'):
        found[key]['area'] = 1
    found['Lotus Pond, Kaohsiung']['at'] = [-45, -150]
    found.pop('Kaohsiung American School', None)

    keep = []
    for key, sign in found.items():
        if 'zhUrl' not in sign:
            sign.pop('zh', None)
        distance = min(math.dist((sign['x'], sign['z']), p) for p in path)
        if distance <= SIGN_RANGE or sign.get('area'):
            keep.append(sign)
        else:
            print('too far', key, round(distance))
    return keep


def main():
    scene = load('scene')
    shape = {part['id']: part['g'] for part in scene['parts']}
    path = thin_out(join(scene['path']))

    # The map stops short of the two pagodas, so add the last piece of each bridge.
    fork = shape[81161402]
    to_dragon, to_tiger = sorted((fork[0], fork[-1]), key=lambda p: p[1])
    last_pieces = [[to_dragon, [-19, -7.5]], [to_tiger, [-26, 12.8]]]

    data = {
        'wiki': signs(path),
        # Every bridge piece, also the short ones and steps: only for walking.
        'walk': [p['g'] for p in scene['parts'] if is_walkway(p)] + last_pieces,
        'lake': join([g for role, g in scene['rings'] if role == 'outer']),
        'isles': [g for role, g in scene['rings'] if role == 'inner'],
        'path': path[::-1],
        'bridges': [p['g'] for p in scene['parts'] if is_bridge(p)] + last_pieces,
        'p': places(shape),
    }
    # One line for each kind of data. "</" would end the script early, so escape it.
    lines = [json.dumps(key) + ':' + json.dumps(value, ensure_ascii=False, separators=(',', ':'))
             for key, value in data.items()]
    text = ('{\n' + ',\n'.join(lines) + '\n}').replace('</', '<\\/')

    page = Path(sys.argv[1]) if len(sys.argv) > 1 else PAGE
    html = page.read_text(encoding='utf-8')
    if html.count(START) != 1:
        sys.exit(f'No map data section found in {page}, so nothing was changed.')
    before, rest = html.split(START)
    after = rest[rest.index(END):]
    page.write_text(before + START + text + after, encoding='utf-8')
    print('updated', page)
    print(len(data['wiki']), 'signs,', len(data['bridges']), 'bridges')


if __name__ == '__main__':
    main()
