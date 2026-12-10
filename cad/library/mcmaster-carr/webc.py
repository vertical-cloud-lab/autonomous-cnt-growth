"""Decode a McMaster-Carr 3-D viewer file (.WEBC: glTF binary with EXT_meshopt_compression) into a trimesh.

McMaster's product pages load these files in their 3-D viewer. They are vendor data and are not committed:
keep them in cad/vendor-cache/mcmaster-carr/<part number>/ (ignored by git). Needs numpy, trimesh and
meshoptimizer (pip install trimesh meshoptimizer). Units in the file are millimeters for metric parts.

    from webc import load_webc; mesh, gltf_json = load_webc(path)
    python cad/library/mcmaster-carr/webc.py FILE.WEBC          # bounds, faces, watertight, volume
"""
from __future__ import annotations

import json
import struct
import sys

import meshoptimizer as mo
import numpy as np
import trimesh


def load_webc(path):
    b = open(path, "rb").read()
    clen, _ = struct.unpack("<I4s", b[12:20])
    js = json.loads(b[20:20 + clen])
    rest = b[20 + clen:]
    blen, _ = struct.unpack("<I4s", rest[:8])
    binb = rest[8:8 + blen]

    def view(i):
        ext = js["bufferViews"][i]["extensions"]["EXT_meshopt_compression"]
        data = np.frombuffer(binb[ext["byteOffset"]:ext["byteOffset"] + ext["byteLength"]], dtype=np.uint8)
        cnt, stride, mode = ext["count"], ext["byteStride"], ext["mode"]
        if mode == "ATTRIBUTES":
            return np.asarray(mo.decode_vertex_buffer(cnt, stride, bytes(data))).reshape(cnt, stride // 4)
        return np.asarray(mo.decode_index_buffer(cnt, stride, bytes(data))).reshape(-1)

    acc = js["accessors"]
    meshes = []
    for mesh in js["meshes"]:
        for prim in mesh["primitives"]:
            pos = view(acc[prim["attributes"]["POSITION"]]["bufferView"])[:, :3]
            idx = view(acc[prim["indices"]]["bufferView"])
            meshes.append(trimesh.Trimesh(vertices=pos.astype(float), faces=idx.reshape(-1, 3), process=True))
    return (meshes[0] if len(meshes) == 1 else trimesh.util.concatenate(meshes)), js


if __name__ == "__main__":
    m, js = load_webc(sys.argv[1])
    print(m.bounds, len(m.faces), m.is_watertight, m.volume)
