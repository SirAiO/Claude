import json, glob, os, re, sys, unicodedata, datetime, collections

W = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.'
rows = {}
for l in open('list.jsonl'):
    r = json.loads(l)
    rows[r['id']] = r

def norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('&', ' und ').replace('ß', 'ss')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

_mm = json.load(open('merge_map.json')) if os.path.exists('merge_map.json') else {}
merge_map = _mm.get('merge', {})
renames = _mm.get('rename', {})
def resolve(k):
    seen = set()
    while k in merge_map and k not in seen:
        seen.add(k); k = merge_map[k]
    return k

entries = []      # one per (video, product)
videos = {}       # videos that mention products (or hack checks)
hacks = []
latest = {}
for f in sorted(glob.glob('results/*.json')):      # b* first, then f* (fix batches override)
    for v in json.load(open(f)):
        latest[v['id']] = v
for v in latest.values():
    if True:
        r = rows.get(v['id'])
        if not r:
            continue
        date = datetime.datetime.fromtimestamp(r['timestamp']).strftime('%Y-%m-%d')
        meta = {'id': v['id'], 'url': f"https://www.tiktok.com/@florganized/video/{v['id']}",
                'date': date, 'kind': v['kind'], 'views': r.get('view_count'),
                'summary': v.get('summary'), 'quality': v.get('transcript_quality')}
        if v['kind'] == 'hack_check':
            hacks.append(meta)
        if v['products']:
            videos[v['id']] = meta
        for p in v['products']:
            if not (p.get('name') or '').strip() or p['name'] == 'Unbekanntes Produkt':
                continue
            key0 = norm((p.get('brand') or '') + ' ' + p['name'])
            if p.get('brand') and norm(p['brand']) and norm(p['name']).startswith(norm(p['brand'])):
                key0 = norm(p['name'])
            key = resolve(key0)
            entries.append({'key': key, 'key0': key0, 'video': v['id'], 'date': date,
                            'recap': bool(p.get('from_recap')) or v['kind'] == 'recap', 'p': p})

by_key = collections.defaultdict(list)
for e in entries:
    by_key[e['key']].append(e)

def best_text(es, field):
    for e in es:
        val = e['p'].get(field)
        if val:
            return val
    return None

products = []
for key, es in by_key.items():
    es.sort(key=lambda e: e['date'], reverse=True)
    fresh = [e for e in es if not e['recap']]
    scored_fresh = [e for e in fresh if e['p'].get('score') is not None]
    scored_any = [e for e in es if e['p'].get('score') is not None]
    prim = (scored_fresh or fresh or scored_any or es)[0]
    p = prim['p']
    score = p.get('score')
    conf = p.get('score_confidence') or 'none'
    if score is None and scored_any:
        # fall back to latest recap score
        e2 = scored_any[0]
        score, conf = e2['p']['score'], e2['p'].get('score_confidence') or 'explicit'
    cats = collections.Counter(e['p']['category'] for e in es if e['p'].get('category') and 'unklar' not in e['p']['category'])
    category = cats.most_common(1)[0][0] if cats else p.get('category') or 'Sonstiges'
    forms = collections.Counter(e['p']['form'] for e in es if e['p'].get('form') not in (None, 'unbekannt'))
    form = forms.most_common(1)[0][0] if forms else 'unbekannt'
    history = []
    seen = set()
    for e in sorted(es, key=lambda e: e['date']):
        sc = e['p'].get('score')
        if sc is None or (e['video'], sc) in seen:
            continue
        seen.add((e['video'], sc))
        history.append({'video': e['video'], 'date': e['date'], 'score': sc, 'recap': e['recap']})
    for e in es:
        for ps in e['p'].get('prior_scores') or []:
            pass
    vids = []
    for e in es:
        if e['video'] not in [x['id'] for x in vids]:
            m = videos[e['video']]
            vids.append({'id': m['id'], 'url': m['url'], 'date': m['date'], 'recap': e['recap']})
    vids.sort(key=lambda x: (x['recap'], -int(x['date'].replace('-', ''))))
    notes = []
    seen_v = {prim['video']}
    for e in es:
        t = e['p'].get('verdict')
        if t and e['video'] not in seen_v:
            seen_v.add(e['video'])
            notes.append({'video': e['video'], 'url': videos[e['video']]['url'], 'date': e['date'], 'recap': e['recap'], 'text': t})
    notes = notes[:3]
    rn = renames.get(key, {})
    if rn.get('category'): category = rn['category']
    if rn.get('form'): form = rn['form']
    products.append({
        'key': key,
        'brand': rn.get('brand') or p.get('brand') or best_text(es, 'brand'),
        'name': rn.get('name') or p['name'],
        'variant': best_text(es, 'variant'),
        'size': best_text(es, 'size'),
        'category': category,
        'form': form,
        'store': best_text(es, 'store'),
        'store_inferred': bool(p.get('store_inferred')) if p.get('store') else False,
        'score': score,
        'score_confidence': conf,
        'buy': p.get('buy_verdict') if p.get('buy_verdict') not in (None, 'null') else None,
        'verdict': p.get('verdict') or best_text(es, 'verdict'),
        'pros': p.get('pros') or [],
        'cons': p.get('cons') or [],
        'price_note': best_text(es, 'price_note'),
        'quote': p.get('quote') or best_text(es, 'quote'),
        'score_source': p.get('score_source'),
        'notes': notes,
        'date': prim['date'],
        'tested_fresh': bool(fresh),
        'history': history,
        'videos': vids,
    })

# manuelle Korrektur: Dauertest-Updates spaeterer Rueckblicke ersetzen die frische Note
OVERRIDES = {
    'ecofreude spulmaschinentabs': (8, 'Im Dauertest später von 9 auf 8 gesenkt (Rückblick-Videos).'),
    'w5 all in one complete tabs': (6, 'Im Dauertest später von 8 auf 6 gesenkt: nach 10 bis 12 Spülgängen Teeverfärbungen in Tassen (Rückblick-Video).'),
}
for x in products:
    if x['key'] in OVERRIDES:
        sc, note = OVERRIDES[x['key']]
        x['score'] = sc
        x['verdict'] = (x['verdict'] or '').rstrip('.') + '. ' + note
        x['tested_fresh'] = True
products.sort(key=lambda x: (-(x['score'] if x['score'] is not None else -1), x['name']))
out = {
    'generated': datetime.date.today().isoformat(),
    'videos_total': len(rows),
    'videos_analyzed': len({f[:-5] for f in os.listdir('transcripts') if f.endswith('.json')}),
    'products': products,
    'hacks': sorted(hacks, key=lambda x: x['date'], reverse=True),
}
os.makedirs('site', exist_ok=True)
json.dump(out, open('site/data.json', 'w'), ensure_ascii=False, indent=1)
open('site/data.js', 'w').write('window.DATA = ' + json.dumps(out, ensure_ascii=False) + ';\n')
print('products', len(products), 'rated', sum(1 for x in products if x['score'] is not None), 'hacks', len(hacks))
