import sys, shutil, sqlite3, json, numpy as np
src, dst, info_json, maxdt = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
shutil.copy(src, dst)
info = {i['name']: i['t'] for i in json.load(open(info_json))}
cls = [('F', 97, 103.5), ('F', 124, 130.2), ('F', 178.5, 188), ('E', 103.6, 116.5), ('B', 130.3, 150.2),
       ('K', 150.2, 159.2), ('K', 171.5, 178.4), ('T', 159.3, 171.4)]
def c_of(t):
    for c, a, b in cls:
        if a <= t <= b: return c
    return '?'
con = sqlite3.connect(dst)
names = {iid: n for iid, n in con.execute('select image_id, name from images')}
rows = con.execute('select pair_id, rows from two_view_geometries where rows > 0').fetchall()
drop, keep = [], 0
for pid, n in rows:
    i2 = pid % 2147483647; i1 = (pid - i2) // 2147483647
    t1, t2 = info[names[i1]], info[names[i2]]
    if c_of(t1) == c_of(t2) or abs(t1 - t2) <= maxdt: keep += 1
    else: drop.append(pid)
for pid in drop:
    con.execute('delete from two_view_geometries where pair_id=?', (pid,)); con.execute('delete from matches where pair_id=?', (pid,))
con.commit(); print('kept', keep, 'dropped', len(drop))
