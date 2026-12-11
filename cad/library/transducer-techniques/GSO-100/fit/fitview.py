import sys, json, importlib.util, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import runview, camfit
import os
BUILD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build.py')
def model():
    spec = importlib.util.spec_from_file_location("g", BUILD); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    return g
def refined_corners(view, drop_edges=(), exclude=()):
    spec = json.load(open(f'/tmp/recon/views/{view}.json'))
    spec['edges'] = [e for e in spec['edges'] if (e[0], e[1]) not in drop_edges]
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        sol, ref, lines = runview.run(spec, verbose=False, free_W=False, free_H=False, fix_f=3000)
    return {k: tuple(map(float, v)) for k, v in ref.items() if k not in exclude}, spec
if __name__ == '__main__':
    g = model(); kp = g.keypoints()
    from PIL import Image
    for view, ex, drop in [('i16', ('x1ypz0',), ()), ('i11', (), ()), ('i06', (), ()), ('i40', (), ()), ('i22', (), ()), ('i47', (), ())]:
        obs, spec = refined_corners(view, drop, ex)
        size = Image.open(spec['img']).size
        for free_pp in (False, True):
            s = camfit.fit(kp, obs, size, free_pp=free_pp)
            print(f"{view} pp_free={free_pp}: f {s['f']:.0f}+-{s['f_sd']:.0f} px, cx {s['cx']:.0f} cy {s['cy']:.0f}, rms {s['rms']:.2f} px, n {s['n']}, dist {s['dist_mm']:.0f} mm")
        json.dump({k: list(v) for k, v in obs.items()}, open(f'/tmp/recon/views/{view}_obs.json', 'w'))
