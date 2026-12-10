import csv, re, collections, sys
from pathlib import Path
R = str(Path(__file__).resolve().parents[3]) + '/'  # repo root
g=list(csv.DictReader(open(R+'design/growth/bom.csv', encoding='utf-8')))
r=list(csv.DictReader(open(R+'bom/bom.csv', encoding='utf-8')))
GROUP={'growth':'Growth','in-situ':'In-situ characterization','mechanical':'Mechanical testing',
       'robotics':'Robotics','control':'Control and safety','safety':'Control and safety'}
rows=[('Growth',x) for x in g]+[(GROUP[x['module']],x) for x in r if x['module']!='growth']
PLACEHOLDER=re.compile(r'^(tbd|tba|n/?a|none|-+|\?|quote only|to quote|by quote|custom|various)$|xxx|\btbd\b|quote only', re.I)
def exact(pn):
    pn=(pn or '').strip()
    return bool(pn) and not PLACEHOLDER.search(pn)
SERVICE_IDS=re.compile(r'^X')            # X1-X3, XM1, XR1, XS1, XS2: shop hours, freight, commissioning, reviews
def drawn(x):
    t=(x['item']+' '+x['vendor']+' '+x['spec']).lower()
    return bool(re.search(r'drawn part|\(machined\)|machined\)|byu (machine )?shop|fabricator|custom', t)) \
        or x['id'] in ('G30',)   # 44 x 32 mm fused-quartz carrier cut to the model (same kind of part as R8)
cnt=collections.defaultdict(collections.Counter); lists=collections.defaultdict(lambda: collections.defaultdict(list))
for grp,x in rows:
    try: q=float(x['qty'] or 0)
    except ValueError: q=0
    if q<=0: continue
    if x['status'].strip().lower()=='dropped':
        lists[grp]['dropped'].append(x['id']); continue
    if exact(x['vendor_pn']) or exact(x['manufacturer_pn']): cat='exact'
    elif SERVICE_IDS.match(x['id']): cat='service'
    elif drawn(x): cat='drawn'
    else: cat='lacking'
    cnt[grp]['lines']+=1; cnt[grp][cat]+=1; lists[grp][cat].append(x['id'])
order=['Growth','In-situ characterization','Mechanical testing','Robotics','Control and safety']
tot=collections.Counter()
for k in order:
    c=cnt[k]; tot.update(c)
    print(k, dict(c))
    for cat in ('drawn','service','lacking','dropped'):
        print('   ',cat, ' '.join(lists[k][cat]))
print('TOTAL', dict(tot))
# show exact lines whose PN text looks non-catalog (spaces or parentheses) for a manual check
for grp,x in rows:
    try: q=float(x['qty'] or 0)
    except ValueError: q=0
    if q>0 and (exact(x['vendor_pn']) or exact(x['manufacturer_pn'])):
        for pn in (x['vendor_pn'],x['manufacturer_pn']):
            if pn and re.search(r'[ ()]', pn): print('CHECK', grp, x['id'], '|', x['vendor_pn'][:60], '|', x['manufacturer_pn'][:60])
