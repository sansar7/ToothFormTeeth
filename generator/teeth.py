"""The sixteen designed tooth types of the permanent dentition and how each is built.

Every design is a right tooth; the left tooth of the same type is its mirror image (export.py).
key: (module, variant, family, arch, type name, Universal right, Universal left, FDI right, FDI left)"""
import importlib

TYPES = {
    'max_central': ('design_incisor', None, 'incisor', 'upper', 'Maxillary central incisor', 8, 9, 11, 21),
    'max_lateral': ('design_incisors', 'max_lateral', 'incisor', 'upper', 'Maxillary lateral incisor', 7, 10, 12, 22),
    'max_canine': ('design_canine', None, 'canine', 'upper', 'Maxillary canine', 6, 11, 13, 23),
    'max_pm1': ('design_premolar', 'max_pm1', 'premolar', 'upper', 'Maxillary first premolar', 5, 12, 14, 24),
    'max_pm2': ('design_premolar', 'max_pm2', 'premolar', 'upper', 'Maxillary second premolar', 4, 13, 15, 25),
    'max_m1': ('design_molars', 'max_m1', 'molar', 'upper', 'Maxillary first molar', 3, 14, 16, 26),
    'max_m2': ('design_molars', 'max_m2', 'molar', 'upper', 'Maxillary second molar', 2, 15, 17, 27),
    'max_m3': ('design_molars', 'max_m3', 'molar', 'upper', 'Maxillary third molar', 1, 16, 18, 28),
    'man_central': ('design_incisors', 'man_central', 'incisor', 'lower', 'Mandibular central incisor', 25, 24, 41, 31),
    'man_lateral': ('design_incisors', 'man_lateral', 'incisor', 'lower', 'Mandibular lateral incisor', 26, 23, 42, 32),
    'man_canine': ('design_man_canine', None, 'canine', 'lower', 'Mandibular canine', 27, 22, 43, 33),
    'man_pm1': ('design_premolar', 'man_pm1', 'premolar', 'lower', 'Mandibular first premolar', 28, 21, 44, 34),
    'man_pm2': ('design_premolar', 'man_pm2', 'premolar', 'lower', 'Mandibular second premolar', 29, 20, 45, 35),
    'man_m1': ('design_molar', None, 'molar', 'lower', 'Mandibular first molar', 30, 19, 46, 36),
    'man_m2': ('design_molars', 'man_m2', 'molar', 'lower', 'Mandibular second molar', 31, 18, 47, 37),
    'man_m3': ('design_molars', 'man_m3', 'molar', 'lower', 'Mandibular third molar', 32, 17, 48, 38),
}
ORDER = ['max_central', 'max_lateral', 'max_canine', 'max_pm1', 'max_pm2', 'max_m1', 'max_m2', 'max_m3',
         'man_central', 'man_lateral', 'man_canine', 'man_pm1', 'man_pm2', 'man_m1', 'man_m2', 'man_m3']


def build(key, h):
    """Builds one tooth type at voxel size h; returns the design result with a complete `info`."""
    module, variant, family, arch, name, ur, ul, fr, fl = TYPES[key]
    mod = importlib.import_module(module)
    res = mod.build(h) if variant is None else mod.build(h, variant)
    res['info'] = dict(res['info'], key=key, family=family, arch=arch, type_name=name, universal=ur, universal_left=ul,
                       fdi=fr, fdi_left=fl, name='%s %s' % (name.split(' ', 1)[0], 'right ' + name.split(' ', 1)[1]))
    res['design'] = mod
    return res


def info(key):
    """What is known about a type without building it."""
    module, variant, family, arch, name, ur, ul, fr, fl = TYPES[key]
    return dict(key=key, family=family, arch=arch, type_name=name, universal=ur, universal_left=ul, fdi=fr, fdi_left=fl,
                name='%s %s' % (name.split(' ', 1)[0], 'right ' + name.split(' ', 1)[1]))
