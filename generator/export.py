"""Writer for designed teeth: glTF binary, the native format."""
import json, struct
import numpy as np
import multimesh as MM
from common import GLTF_MATERIALS

# Native frame: right-handed, millimetres, +Y facial, +Z occlusal, origin on the root axis at the
# facial cervical line. +X is mesial for upper-right and lower-left teeth and distal for the others.
# The colour, roughness and index of refraction of each interface are in common.GLTF_MATERIALS.


def mesial_sign(info):
    upper = info['arch'] == 'upper'; right = info.get('side', 'right') == 'right'
    return 1.0 if upper == right else -1.0


def to_native(m, s):
    """Design frame (x mesial) to the native right-handed frame."""
    out = dict(m)
    k = np.array([s, 1.0, 1.0])
    out['v'] = m['v'] * k; out['n'] = m['n'] * k
    if s < 0:
        out['f'] = m['f'][:, ::-1].copy()
    return out


def write_glb(path, patches, extras):
    """One mesh per interface: POSITION, NORMAL, _DEPTH (mm to the next interface inwards) and indices."""
    blob = bytearray(); views = []; accessors = []; meshes = []; nodes = []; materials = []

    def add(arr, target, ctype, atype, minmax=False):
        while len(blob) % 4:
            blob.append(0)
        data = arr.tobytes()
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(data), target=target))
        blob.extend(data)
        acc = dict(bufferView=len(views) - 1, componentType=ctype, count=int(len(arr)) if atype != 'SCALAR' or arr.ndim == 1 else int(arr.size), type=atype)
        if minmax:
            acc['min'] = [float(x) for x in arr.min(axis=0)]; acc['max'] = [float(x) for x in arr.max(axis=0)]
        accessors.append(acc)
        return len(accessors) - 1

    for name in MM.PATCHES.values():
        p = patches[name]
        pos = add(p['v'].astype('<f4'), 34962, 5126, 'VEC3', True)
        nrm = add(p['n'].astype('<f4'), 34962, 5126, 'VEC3')
        dep = add(p['depth'].astype('<f4'), 34962, 5126, 'SCALAR')
        idx = add(p['f'].astype('<u4').ravel(), 34963, 5125, 'SCALAR')
        gm = GLTF_MATERIALS[name]; c = gm['color']
        materials.append(dict(name=name, doubleSided=True, pbrMetallicRoughness=dict(
            baseColorFactor=[c[0], c[1], c[2], 1.0], metallicFactor=0.0, roughnessFactor=gm['roughness']),
            extensions=dict(KHR_materials_ior=dict(ior=gm['ior']))))
        meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=pos, NORMAL=nrm, _DEPTH=dep), indices=idx, material=len(materials) - 1)],
                           extras=dict(outer_tissue=name and {'enamel_surface': 'air', 'root_surface': 'air', 'dej': 'enamel', 'pulp_wall': 'dentin'}[name],
                                       inner_tissue={'enamel_surface': 'enamel', 'root_surface': 'dentin', 'dej': 'dentin', 'pulp_wall': 'pulp'}[name])))
        nodes.append(dict(name=name, mesh=len(meshes) - 1))
    root = dict(name=extras.get('name', 'tooth'), children=list(range(len(nodes))),
                matrix=[0.001, 0, 0, 0, 0, 0, -0.001, 0, 0, 0.001, 0, 0, 0, 0, 0, 1])   # mm, Z-up -> metres, Y-up
    nodes.append(root)
    doc = dict(asset=dict(version='2.0', generator='ToothForm designed-tooth generator'), extensionsUsed=['KHR_materials_ior'], scene=0,
               scenes=[dict(nodes=[len(nodes) - 1])], nodes=nodes, meshes=meshes, materials=materials,
               accessors=accessors, bufferViews=views, buffers=[dict(byteLength=len(blob))], extras=extras)
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    while len(blob) % 4:
        blob.append(0)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(js) + 8 + len(blob)))
        fh.write(struct.pack('<I4s', len(js), b'JSON')); fh.write(js)
        fh.write(struct.pack('<I4s', len(blob), b'BIN\x00')); fh.write(bytes(blob))
