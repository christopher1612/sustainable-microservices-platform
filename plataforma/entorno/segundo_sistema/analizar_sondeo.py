"""Feasibility probe for a second benchmark; not part of the platform.
Record: documentacion/solucion/factibilidadSegundoSistema.md.

Usage: analizar_sondeo.py out.json svc1,svc2,... start_s end_s
Fetch traces for each service from Jaeger (127.0.0.1:16687), dedupe, analyze."""
import json, sys, urllib.request, collections, re
out, svcs, S, E = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]), int(sys.argv[4])
traces = {}
for svc in svcs:
    url = f"http://127.0.0.1:16687/api/traces?service={svc}&start={S}000000&end={E}000000&limit=5000"
    d = json.load(urllib.request.urlopen(url, timeout=120))
    for t in d.get('data') or []:
        traces[t['traceID']] = t
json.dump({'data': list(traces.values())}, open(out, 'w'))
print('traces', len(traces))
appset = set(svcs)
kinds = collections.Counter(); tagkeys = collections.defaultdict(collections.Counter)
size_keys = collections.Counter(); logkeys = collections.Counter()
edges_method = collections.Counter(); edges_child = collections.Counter(); agree = collections.Counter()
conn = collections.Counter(); svc_per_trace = collections.Counter()
def norm_rpc(tags):
    m = tags.get('rpc.service') or (tags.get('rpc.method') or '').split('/')[0]
    if not m: return None
    return m.split('.')[-1].lower()
for t in traces.values():
    pr = t['processes']; spans = {s['spanID']: s for s in t['spans']}
    children = collections.defaultdict(list)
    roots = 0
    for s in t['spans']:
        parents = [r['spanID'] for r in s.get('references') or [] if r['refType'] == 'CHILD_OF']
        if parents and parents[0] in spans: children[parents[0]].append(s)
        else: roots += 1
    conn['1 root' if roots == 1 else f'{roots} roots'] += 1
    svc_per_trace[len({pr[s['processID']]['serviceName'] for s in t['spans']})] += 1
    for s in t['spans']:
        src = pr[s['processID']]['serviceName']
        tags = {x['key']: x['value'] for x in s['tags']}
        k = tags.get('span.kind', 'none'); kinds[(src, k)] += 1
        for key in tags:
            if re.search(r'size|bytes|length|message', key, re.I): size_keys[key] += 1
            if k == 'client': tagkeys[src][key] += 1
        for l in s.get('logs') or []:
            for f in l['fields']: logkeys[(f['key'], str(f['value'])[:40] if f['key'] in ('event','message.type','name') else '')] += 1
        if k != 'client': continue
        tm = norm_rpc(tags)
        if tm: edges_method[(src, tm)] += 1
        ch = [pr[c['processID']]['serviceName'] for c in children.get(s['spanID'], [])
              if pr[c['processID']]['serviceName'] != src]
        tc = ch[0] if ch else None
        edges_child[(src, tc)] += 1
        agree[(src, tm, tc)] += 1
print('span kinds per service:'); [print('  ', k, v) for k, v in sorted(kinds.items())]
print('client tag keys per service:'); [print('  ', s, sorted(c)) for s, c in tagkeys.items()]
print('size-like keys:', dict(size_keys)); print('log fields:', dict(logkeys))
print('connectivity:', dict(conn), 'services per trace:', dict(sorted(svc_per_trace.items())))
print('edges (src, target via rpc.method | child server span):')
for (src, tm, tc), v in sorted(agree.items(), key=lambda x: (x[0][0], str(x[0][1]))): print(f'   {src} -> method:{tm} child:{tc}  {v}')
