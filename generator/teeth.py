"""The sixteen designed tooth types of the permanent dentition and how each is built.

Every design is a right tooth, in the module design_<key>.py; the left tooth of the same type is its mirror image
(export.py). key: (family, arch, type name, Universal right, Universal left, FDI right, FDI left)"""
import importlib

TYPES = {
    'max_central': ('incisor', 'upper', 'Maxillary central incisor', 8, 9, 11, 21),
    'max_lateral': ('incisor', 'upper', 'Maxillary lateral incisor', 7, 10, 12, 22),
    'max_canine': ('canine', 'upper', 'Maxillary canine', 6, 11, 13, 23),
    'max_pm1': ('premolar', 'upper', 'Maxillary first premolar', 5, 12, 14, 24),
    'max_pm2': ('premolar', 'upper', 'Maxillary second premolar', 4, 13, 15, 25),
    'max_m1': ('molar', 'upper', 'Maxillary first molar', 3, 14, 16, 26),
    'max_m2': ('molar', 'upper', 'Maxillary second molar', 2, 15, 17, 27),
    'max_m3': ('molar', 'upper', 'Maxillary third molar', 1, 16, 18, 28),
    'man_central': ('incisor', 'lower', 'Mandibular central incisor', 25, 24, 41, 31),
    'man_lateral': ('incisor', 'lower', 'Mandibular lateral incisor', 26, 23, 42, 32),
    'man_canine': ('canine', 'lower', 'Mandibular canine', 27, 22, 43, 33),
    'man_pm1': ('premolar', 'lower', 'Mandibular first premolar', 28, 21, 44, 34),
    'man_pm2': ('premolar', 'lower', 'Mandibular second premolar', 29, 20, 45, 35),
    'man_m1': ('molar', 'lower', 'Mandibular first molar', 30, 19, 46, 36),
    'man_m2': ('molar', 'lower', 'Mandibular second molar', 31, 18, 47, 37),
    'man_m3': ('molar', 'lower', 'Mandibular third molar', 32, 17, 48, 38),
}
ORDER = ['max_central', 'max_lateral', 'max_canine', 'max_pm1', 'max_pm2', 'max_m1', 'max_m2', 'max_m3',
         'man_central', 'man_lateral', 'man_canine', 'man_pm1', 'man_pm2', 'man_m1', 'man_m2', 'man_m3']


# Depth of the growth lines (perikymata) on each type's enamel, mm: the medians recorded in materials.py. They are drawn
# two to six times further apart than real ones, so that a 0.05 mm mesh can hold them, and in the cervical part only, where
# real ones are densest; higher up, lines so far apart would read as steps. A coarser mesh leaves them out.
LINES = dict(dict.fromkeys(ORDER, 0.0024), max_central=0.0018, max_lateral=0.0020, max_canine=0.0042, man_central=0.0020, man_lateral=0.0020,
             man_canine=0.0036, max_pm1=0.0030, max_pm2=0.0030, man_pm1=0.0030, man_pm2=0.0030)


def design(key):
    """The parts of one tooth type (anatomy.Tooth), with the growth lines of its enamel and a cervical line that is a little
    uneven (0.02 mm), as natural ones are."""
    import geom
    tooth = importlib.import_module('design_' + key).design()
    height = tooth.targets['crown_length']
    tooth.lines = geom.GrowthLines(100 + TYPES[key][3], LINES[key], fade=(0.12 * height, 0.46 * height))
    tooth.cej = geom.Wander(tooth.cej, 200 + TYPES[key][3])
    return tooth


def build(key, h):
    """Builds one tooth type at voxel size h: its interfaces (multimesh.py), the fields and grid they come from, what is
    known about the type, and the landmarks measure.py measures it by."""
    import anatomy
    tooth = design(key)
    patches, fields, grid = anatomy.surfaces(tooth, h)
    return dict(grid=grid, fields=fields, patches=patches, info=dict(info(key), targets=tooth.targets), landmarks=tooth.landmarks, tooth=tooth)


def info(key):
    """What is known about a type without building it."""
    family, arch, name, ur, ul, fr, fl = TYPES[key]
    return dict(key=key, family=family, arch=arch, type_name=name, universal=ur, universal_left=ul, fdi=fr, fdi_left=fl,
                name='%s %s' % (name.split(' ', 1)[0], 'right ' + name.split(' ', 1)[1]))
