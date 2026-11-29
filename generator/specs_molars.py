"""Design data of the molars built by design_molars.py. Every list of pairs is (height above the buccal
cervical line, value) control points in millimetres; plan positions are (x mesial, y buccal).
Recorded values the numbers aim at are cited in docs/METHODS.md and references.py."""
import copy
import numpy as np
from toothgen import smoothstep


def _info(key, universal, name, arch, **targets):
    return dict(key=key, family='molar', universal=universal, arch=arch, name=name, targets=targets)


def _section_upper(horn_x=(2.05, 1.25), horn_y=None, floor=-1.05):
    def make(curves):
        (xmb, ymb), (xp, yp), (xdb, ydb) = curves['mb'], curves['p'], curves['db']
        def fl(Y, Z):          # buccal side through the mesiobuccal canal, palatal side through the palatal canal
            low = smoothstep(-Z, -floor - 1.1, -floor); bl = smoothstep(Y, -1.2, 0.6)
            return low * (bl * xmb(Z) + (1 - bl) * xp(Z)) + (1 - low) * (bl * horn_x[0] + (1 - bl) * horn_x[1])
        def md(X, Z):          # through the two buccal horns and the two buccal canals
            low = smoothstep(-Z, -floor - 1.1, -floor); mes = smoothstep(X, -0.6, 0.9)
            hy = (1.70 + np.clip((Z - 0.9) * 0.31, 0.0, 0.75)) if horn_y is None else horn_y      # along the buccal horns
            return low * (mes * ymb(Z) + (1 - mes) * ydb(Z)) + (1 - low) * hy
        return dict(fl=fl, md=md)
    return make


def _section_lower(horn_y=1.25, y_distal=-0.10, distal_via=None):
    """Paths the two long sections of a lower molar are drawn along. distal_via = (z0, z1, y, z2) turns the
    drawing from the distobuccal horn towards the distal canal in two steps: to the plane y between the levels
    z0 and z1 (inside the chamber, above the canal's top), then on to the canal by z2. Without it the path can
    leave the chamber before it reaches a canal that starts inside the chamber's outline, and draw a spur of
    dentin that is not in the tooth."""
    def make(curves):
        (xmb, ymb), (xd, yd) = curves.get('mb', curves.get('mesial')), curves['distal']
        def md(X, Z):          # through the buccal horns, the mesiobuccal canal and the distal canal
            low = smoothstep(-Z, 0.0, 1.6); mes = smoothstep(X, -0.8, 0.8)
            if distal_via is None:
                dist = horn_y * (1.0 - low) + low * yd(Z)
            else:
                z0, z1, ym, z2 = distal_via
                dist = horn_y + (ym - horn_y) * smoothstep(-Z, -z0, -z1) + (yd(Z) - ym) * smoothstep(-Z, -z1, -z2)
            return mes * (horn_y * (1.0 - low) + low * ymb(Z)) + (1.0 - mes) * dist
        return dict(fl=lambda q: xmb(q), md=md)
    return make


# ================================================================================================
# Maxillary first molar (#3): rhomboid crown, four cusps and a cusp of Carabelli, an oblique ridge,
# three roots (mesiobuccal, distobuccal, palatal) and four canals (the second mesiobuccal canal
# joins the first in the apical third).
MAX_M1 = dict(
    info=_info('max_m1', 3, 'Maxillary right first molar', 'upper', crown_length=7.5, root_length=13.4, crown_md=10.2,
               cervix_md=7.95, crown_fl=11.25, cervix_fl=10.35, cej_mesial=1.0, cej_distal=0.0),
    seed=300, lo=(-6.3, -7.9, -14.4), hi=(6.3, 6.6, 9.3),
    walls=dict(
        XM=[(-5.0, 3.65), (-3.0, 3.80), (-1.5, 3.90), (0.0, 3.98), (1.0, 4.30), (2.5, 4.75), (4.0, 5.00), (5.2, 5.08), (6.2, 4.95),
            (7.0, 4.70), (8.0, 4.30), (9.6, 4.00)],
        XD=[(-5.0, -3.70), (-3.0, -3.85), (-1.5, -3.92), (0.0, -3.98), (1.0, -4.32), (2.5, -4.80), (3.8, -5.05), (4.6, -5.12),
            (5.6, -4.98), (6.5, -4.68), (7.5, -4.20), (9.6, -3.80)],
        YB=[(-5.0, 4.75), (-2.0, 4.98), (0.0, 5.12), (0.8, 5.42), (1.8, 5.55), (3.0, 5.42), (4.5, 5.00), (6.0, 4.45), (7.0, 4.02),
            (7.5, 3.82), (8.0, 3.58), (9.6, 3.00)],
        YL=[(-5.0, -4.90), (-2.0, -5.10), (0.0, -5.22), (1.0, -5.40), (2.5, -5.65), (3.8, -5.72), (5.0, -5.55), (6.2, -5.15),
            (7.2, -4.70), (8.0, -4.28), (9.6, -3.60)],
        converge=(-0.03, 0.04, 0.07), half_bl=5.5, half_md=5.0, scale=(0.984, 0.988),
        mu=[(-5.0, 0.50), (0, 0.50), (3, 0.52), (9.6, 0.52)], lam=[(-5.0, 0.50), (0, 0.50), (3, 0.52), (9.6, 0.52)],
        n=([(-5.0, 2.6), (0, 2.7), (3, 2.9), (9.6, 2.9)], [(-5.0, 2.6), (0, 2.5), (3, 2.4), (9.6, 2.4)],
           [(-5.0, 2.6), (0, 2.6), (3, 2.8), (9.6, 2.8)], [(-5.0, 2.6), (0, 2.5), (3, 2.4), (9.6, 2.4)])),
    wall_features=[
        ('groove', 'buccal', 0.55, 0.28, 3.9, 5.6, 0.50),                 # buccal groove, ending half-way down the surface
        ('groove', 'lingual', -1.35, 0.26, 3.7, 5.6, 0.50),               # lingual groove between the two lingual cusps
        ('pit', 'lingual', -1.35, 3.75, 0.12, 0.40),
        ('bump', 'lingual', 2.45, 4.75, 0.42, 1.05, 0.95),                # cusp of Carabelli on the mesiolingual cusp
        ('groove', 'lingual', 2.45, 0.10, 5.2, 5.9, 0.9),
        ('trunk', 'buccal', 0.10, 0.25, 0.9, 3.0, 1.0), ('trunk', 'mesial', -1.30, 0.22, 0.9, 3.0, 1.0),
        ('trunk', 'distal', -0.50, 0.22, 0.9, 3.0, 1.0)],
    occlusal=dict(
        cusps=dict(
            MB=dict(tip=(3.00, 3.55), h=7.50, slope=0.90, ridge=(-0.55, -1.0), ridge_slope=0.60, round=0.95, enamel_tip=0.72),
            DB=dict(tip=(-1.92, 2.92), h=7.40, slope=0.92, ridge=(0.45, -0.89), ridge_slope=0.58, round=0.85, enamel_tip=0.80),
            ML=dict(tip=(0.97, -3.38), h=7.80, slope=0.86, ridge=(-0.10, 1.0), ridge_slope=0.66, round=1.15, enamel_tip=1.28),
            DL=dict(tip=(-3.25, -3.62), h=6.90, slope=0.96, ridge=(0.45, 0.9), ridge_slope=0.66, round=0.85, enamel_tip=0.90)),
        ridges=[dict(pts=[(0.97, -3.38, 7.70), (0.40, -2.00, 6.90), (-0.30, -0.55, 6.22), (-1.05, 1.05, 6.38), (-1.92, 2.92, 7.30)], slope=0.72, round=0.6),   # oblique ridge
                dict(pts=[(4.35, 2.70, 6.45), (4.50, 0.30, 6.35), (4.00, -2.70, 6.50)], slope=0.95),      # mesial marginal ridge
                dict(pts=[(-3.85, 2.30, 5.95), (-4.25, 0.30, 5.75), (-4.55, -1.70, 5.85)], slope=0.95)],  # distal marginal ridge
        grooves=[([(0.70, 0.45), (1.70, 0.35), (2.80, 0.25), (3.50, 0.20)], 0.27, 0.23),                  # central groove
                 ([(0.70, 0.45), (0.60, 1.80), (0.55, 3.00), (0.55, 4.00), (0.55, 5.60)], 0.27, 0.25),    # buccal groove
                 ([(-3.45, 0.45), (-2.85, -0.45), (-2.25, -1.50), (-1.75, -2.60), (-1.45, -3.60), (-1.35, -4.60), (-1.35, -5.90)], 0.26, 0.24),   # distal oblique and lingual grooves
                 ([(0.70, 0.45), (-0.30, -0.10), (-1.40, -0.55), (-2.25, -1.00)], 0.06, 0.20)],            # transverse groove of the oblique ridge
        supplemental=[([(3.50, 0.20), (3.95, 1.15), (4.05, 1.95)], 0.11), ([(3.50, 0.20), (3.80, -0.90), (3.70, -1.80)], 0.11),
                      ([(3.50, 0.20), (4.30, 0.25), (5.00, 0.30)], 0.08), ([(1.70, 0.35), (2.10, 1.25), (2.20, 1.95)], 0.10),
                      ([(0.60, 1.80), (1.15, 2.30), (1.55, 2.50)], 0.07), ([(0.60, 1.80), (-0.05, 2.20), (-0.55, 2.40)], 0.07),
                      ([(-0.30, -0.10), (-0.75, 0.90), (-0.95, 1.60)], 0.08), ([(1.70, 0.35), (2.00, -0.80), (2.10, -1.70)], 0.10),
                      ([(0.70, 0.45), (0.75, -0.75), (0.60, -1.55)], 0.08), ([(-2.25, -1.50), (-2.95, -1.85), (-3.45, -1.95)], 0.08),
                      ([(-3.45, 0.45), (-3.85, 1.20), (-3.80, 1.80)], 0.10), ([(-3.45, 0.45), (-4.20, 0.35), (-4.95, 0.30)], 0.09),
                      ([(-2.85, -0.45), (-3.55, -0.95), (-3.95, -1.20)], 0.08), ([(-1.75, -2.60), (-2.30, -2.70), (-2.70, -2.65)], 0.06),
                      ([(-1.40, -0.55), (-1.25, -1.40), (-0.95, -2.00)], 0.06), ([(2.80, 0.25), (2.75, -0.60), (2.60, -1.20)], 0.06)],
        pits=[((0.70, 0.45), 0.20, 0.55), ((3.45, 0.20), 0.15, 0.50), ((-3.40, 0.40), 0.16, 0.50)]),
    roots=[
        dict(name='mb', cx=[(0.0, 1.95), (-2.0, 1.97), (-4.0, 2.00), (-6.0, 2.15), (-8.0, 2.35), (-10.0, 2.35), (-11.5, 2.05), (-12.5, 1.80), (-14.4, 1.75)],
             a=[(0.0, 2.00), (-2.0, 1.95), (-4.0, 1.90), (-6.0, 1.60), (-8.0, 1.35), (-10.0, 1.12), (-11.5, 0.90), (-12.5, 0.70), (-14.4, 0.65)],
             cy=[(0.0, 1.80), (-2.0, 1.85), (-4.0, 1.85), (-6.0, 2.20), (-8.0, 2.40), (-10.0, 2.40), (-11.5, 2.25), (-12.5, 2.10), (-14.4, 2.05)],
             b=[(0.0, 3.30), (-2.0, 3.20), (-4.0, 3.10), (-6.0, 2.50), (-8.0, 1.95), (-10.0, 1.50), (-11.5, 1.10), (-12.5, 0.80), (-14.4, 0.75)],
             n=(2.5, 2.3, 2.3, 2.5), hollows=[((-1.0, 0.0), 0.50, 4.6, 6.2, 9.5, 11.5), ((1.0, 0.0), 0.22, 3.0, 5.0, 9.0, 11.5)],
             apex=(1.80, 2.10, -12.5, 0.70, 1.5, 0.45)),
        dict(name='db', cx=[(0.0, -1.95), (-2.0, -1.92), (-4.0, -1.90), (-6.0, -2.30), (-8.0, -2.75), (-10.0, -3.00), (-11.2, -2.95), (-12.1, -2.85), (-14.4, -2.80)],
             a=[(0.0, 2.00), (-2.0, 2.00), (-4.0, 2.00), (-6.0, 1.55), (-8.0, 1.30), (-10.0, 1.05), (-11.2, 0.85), (-12.1, 0.65), (-14.4, 0.60)],
             cy=[(0.0, 2.30), (-2.0, 2.30), (-4.0, 2.30), (-4.4, 2.35), (-6.0, 2.70), (-8.0, 2.75), (-10.0, 2.55), (-11.2, 2.35), (-12.1, 2.20), (-14.4, 2.15)],
             b=[(0.0, 2.80), (-2.0, 2.75), (-4.0, 2.70), (-4.4, 2.60), (-6.0, 1.90), (-8.0, 1.50), (-10.0, 1.15), (-11.2, 0.90), (-12.1, 0.68), (-14.4, 0.62)],
             n=(2.2, 2.3, 2.2, 2.2), hollows=[((1.0, 0.0), 0.15, 4.6, 6.0, 9.0, 11.0)],
             apex=(-2.85, 2.20, -12.1, 0.60, 1.6, 0.8)),
        dict(name='p', cx=[(0.0, -0.20), (-4.0, -0.20), (-6.0, -0.25), (-8.0, -0.30), (-10.0, -0.30), (-12.0, -0.25), (-13.4, -0.20), (-14.4, -0.20)],
             a=[(0.0, 3.50), (-2.0, 3.45), (-4.0, 3.35), (-6.0, 2.85), (-8.0, 2.40), (-10.0, 2.00), (-12.0, 1.45), (-13.0, 1.00), (-14.4, 0.90)],
             cy=[(0.0, -3.00), (-2.0, -3.20), (-4.0, -3.45), (-6.0, -4.20), (-8.0, -4.75), (-10.0, -5.05), (-11.5, -5.05), (-12.6, -4.80), (-13.4, -4.55), (-14.4, -4.50)],
             b=[(0.0, 2.30), (-2.0, 2.25), (-4.0, 2.20), (-6.0, 2.10), (-8.0, 1.95), (-10.0, 1.75), (-11.5, 1.45), (-12.6, 1.10), (-13.4, 0.80), (-14.4, 0.75)],
             n=(2.3, 2.3, 2.5, 2.5), hollows=[((0.0, -1.0), 0.14, 3.5, 5.5, 10.0, 12.5), ((0.0, 1.0), 0.16, 4.8, 6.2, 9.5, 12.0)],
             apex=(-0.20, -4.55, -13.4, 0.75, 1.5, 1.6))],
    # furcation roof: entrances 3.9 mm (mesial), 3.9 mm (buccal) and 4.4 mm (distal) below the cervical line, domed in the middle
    furcation=dict(plane=(-4.185, 0.130, 0.061, 0.50, 2.4), centre=(0.1, -0.2), inset=0.18, blend=0.8, reach=1.5),
    morph=(0.8, 3.3), root_blend=0.30, rim=0.60,
    cej=dict(mesial=0.78, distal=0.12, lingual=0.10, dips=[(0.10, 0.10, 1.0, 1.0, 0.0)]),
    perikymata=0.0012, scallop=0.007,
    enamel=dict(wall_l=1.58, wall_b=1.15, tip=1.20, incline=1.60, z0=4.8, z1=6.5, span=5.5, prox=(0.12, 0.30)),
    # Pulp. The chamber is a reduced copy of the crown: rhomboid, broader buccolingually, its roof (about 6.4 mm below
    # the mesiobuccal cusp tip) sagging between four broad horns, its walls converging to a convex floor about 2.9 mm
    # above the furcation. The floor is drawn through the four orifices: mesiobuccal, the second mesiobuccal 2 mm
    # palatal of it and mesial of the line to the palatal orifice, distobuccal 2.8 mm distal and a little palatal, palatal the largest.
    # The second mesiobuccal canal runs into the first in the apical third; otherwise every canal is separate.
    pulp=dict(
        chamber=dict(centre=(0.30, 0.10), half_md=(1.80, 1.50), half_bl=(2.38, 2.52), md_by_y=0.12, bl_by_x=0.0, n=2.4,
                     roof=0.82, floor=-1.05, floor_drop=0.40, floor_margin=0.36, floor_grooves='auto'),
        horns=[((1.80, 1.85, 0.70), (2.50, 2.50, 3.17), 0.66, 0.15), ((-0.70, 1.60, 0.70), (-1.55, 2.30, 2.55), 0.58, 0.15),
               ((1.05, -1.70, 0.70), (1.15, -2.50, 2.85), 0.66, 0.15), ((-0.80, -1.55, 0.70), (-2.00, -2.35, 2.05), 0.52, 0.14)],
        canals=dict(
            mb=dict(xc=[(-12.0, 1.86), (-10.0, 2.32), (-8.0, 2.44), (-6.0, 2.36), (-4.0, 2.26), (-2.0, 2.18), (-1.0, 2.15), (0.5, 2.12)],
                    yc=[(-12.0, 2.22), (-11.0, 2.62), (-10.0, 2.92), (-8.0, 3.02), (-6.0, 2.88), (-4.0, 2.62), (-2.0, 2.40), (-1.0, 2.32), (0.5, 2.28)],
                    r_bl=[(-12.0, 0.115), (-11.5, 0.12), (-10.5, 0.14), (-7.5, 0.23), (-4.0, 0.30), (-2.5, 0.35), (-1.4, 0.42), (0.4, 0.44)],
                    r_md=[(-12.0, 0.10), (-11.5, 0.10), (-10.5, 0.105), (-7.5, 0.13), (-4.0, 0.19), (-2.5, 0.24), (-1.4, 0.33), (0.4, 0.35)],
                    top=-0.50, bottom=-12.0),
            mb2=dict(xc=[(-9.6, 2.40), (-8.0, 2.42), (-6.0, 2.34), (-4.0, 2.20), (-2.0, 1.92), (-1.0, 1.85), (0.5, 1.82)],
                     yc=[(-9.6, 2.92), (-8.8, 2.55), (-7.6, 1.95), (-6.0, 1.38), (-4.0, 0.90), (-2.0, 0.50), (-1.0, 0.40), (0.5, 0.35)],
                     r_bl=[(-9.6, 0.10), (-7.0, 0.11), (-4.0, 0.14), (-2.5, 0.18), (-1.4, 0.24), (0.4, 0.25)],
                     r_md=[(-9.6, 0.10), (-7.0, 0.10), (-4.0, 0.12), (-2.5, 0.15), (-1.4, 0.21), (0.4, 0.22)], top=-0.50, bottom=-9.5),
            db=dict(xc=[(-11.6, -2.90), (-10.0, -2.98), (-8.0, -2.78), (-6.0, -2.36), (-5.0, -1.92), (-4.0, -1.42), (-3.0, -0.96), (-2.0, -0.62), (-1.0, -0.50), (0.5, -0.45)],
                    yc=[(-11.6, 2.32), (-10.0, 2.55), (-8.0, 2.75), (-6.0, 2.75), (-4.0, 2.48), (-3.0, 2.15), (-2.0, 1.86), (-1.0, 1.76), (0.5, 1.70)],
                    r_bl=[(-11.6, 0.11), (-11.1, 0.11), (-10.1, 0.12), (-7.1, 0.16), (-4.0, 0.21), (-2.5, 0.26), (-1.4, 0.33), (0.4, 0.34)],
                    r_md=[(-11.6, 0.10), (-11.1, 0.10), (-10.1, 0.105), (-7.1, 0.13), (-4.0, 0.18), (-2.5, 0.23), (-1.4, 0.30), (0.4, 0.31)],
                    top=-0.50, bottom=-11.6),
            p=dict(xc=[(-12.9, -0.20), (-10.0, -0.30), (-6.0, -0.30), (-4.0, -0.38), (-2.0, -0.45), (-1.0, -0.42), (0.5, -0.38)],
                   yc=[(-12.9, -4.60), (-11.5, -5.00), (-10.0, -5.05), (-8.0, -4.75), (-6.0, -4.20), (-4.0, -3.50), (-2.0, -2.75), (-1.0, -2.40), (0.5, -2.25)],
                   r_md=[(-12.9, 0.16), (-12.4, 0.165), (-11.4, 0.20), (-8.4, 0.37), (-5.0, 0.48), (-2.5, 0.55), (-1.4, 0.62), (0.4, 0.64)],
                   r_bl=[(-12.9, 0.14), (-12.4, 0.145), (-11.4, 0.16), (-8.4, 0.24), (-5.0, 0.32), (-2.5, 0.39), (-1.4, 0.47), (0.4, 0.49)],
                   top=-0.50, bottom=-12.9)),
        wall=[(-14.4, 0.28), (-13.0, 0.40), (-11.0, 0.62), (-7.0, 0.85), (-2.0, 1.0), (10, 1.0)]),
    section=_section_upper(), section_z=(5.0, 0.4, -1.5, -6.0, -10.0),
    landmarks=dict(fossa=(0.70, 0.45), chamber=(0.30, 0.10), furcation=(0.1, -0.2),
                   trunk=dict(buccal=(0.10, 4.2), mesial=(3.2, -1.3), distal=(-3.2, -0.5)),
                   roots=dict(mb=(0.9, 6.3, -0.2, 6.6), db=(-6.3, -0.9, 0.9, 6.6), p=(-3.6, 3.4, -7.9, -2.3)),
                   canals=dict(mb=(1.0, 4.5, 1.9, 5.5), db=(-4.6, -1.0, 1.4, 5.0), p=(-2.0, 1.8, -7.0, -2.3)),
                   orifices=dict(mb=(1.2, 3.6, 1.55, 3.6), mb2=(0.9, 3.0, 0.0, 1.45), db=(-2.4, 0.2, 0.9, 3.2), p=(-2.2, 1.0, -3.8, -1.2))),
)



# ------------------------------------------------------------------------------------------------
# The second and third maxillary molars follow the first: the same plan, mesiodistally smaller, with a
# smaller distolingual cusp, no cusp of Carabelli, and roots that are shorter, closer together and
# inclined distally. They are derived from the first molar's data and then given their own cusps.

def _zmap(pts, kz):
    return [((z * kz if z < 0 else z), v) for z, v in pts]


def _derive_upper(base, key, universal, name, targets, seed, sx, kz, kx, lean, ky_b, ky_p, kw, crown_k):
    S = copy.deepcopy(base)
    S['info'] = _info(key, universal, name, 'upper', **targets)
    S['seed'] = seed
    S['section'] = _section_upper(horn_x=(2.05 * sx, 1.25 * sx))
    def fx(z, v):          # plan positions follow the crown at the orifices and the roots further down
        k = sx + (kx - sx) * float(smoothstep(-z, 0.6, 4.0))
        return k * v - lean * max(-z, 0.0) * kz
    fyb = lambda z, v: 2.3 + (v - 2.3) * ky_b
    fyp = lambda z, v: -3.0 + (v + 3.0) * ky_p
    for R in S['roots']:
        fy = fyp if R['name'] == 'p' else fyb
        R['cx'] = [(z * kz, fx(z, v)) for z, v in R['cx']]
        R['cy'] = [(z * kz, fy(z, v)) for z, v in R['cy']]
        R['a'] = [(z * kz, v * (kx if z > -4.5 else kw)) for z, v in R['a']]
        R['b'] = [(z * kz, v * (1.0 if z > -4.5 else kw)) for z, v in R['b']]
        R['hollows'] = [(d, depth, z0 * kz, z1 * kz, z2 * kz, z3 * kz) for d, depth, z0, z1, z2, z3 in R['hollows']]
        ax, ay, az, rad, slope, ky = R['apex']
        R['apex'] = (fx(az, ax), fy(az, ay), az * kz, rad, slope, ky)
    P = S['pulp']
    for name_, N in P['canals'].items():
        fy0 = fyp if name_ == 'p' else fyb
        fy = lambda z, v: v + float(smoothstep(-z, 0.6, 3.0)) * (fy0(z, v) - v)
        N['xc'] = [((z * kz if z < 0 else z), fx(z, v)) for z, v in N['xc']]
        N['yc'] = [((z * kz if z < 0 else z), fy(z, v)) for z, v in N['yc']]
        N['r_md'] = _zmap(N['r_md'], kz); N['r_bl'] = _zmap(N['r_bl'], kz)
        N['bottom'] = N['bottom'] * kz
    C = P['chamber']
    C['centre'] = (C['centre'][0] * sx, C['centre'][1])
    C['half_md'] = tuple(v * sx for v in C['half_md'])
    P['horns'] = [((a[0] * sx, a[1], a[2]), (b[0] * sx, b[1], b[2] * crown_k), ra, rb) for a, b, ra, rb in P['horns']]
    P['wall'] = _zmap(P['wall'], kz)
    O = S['occlusal']
    px = lambda pts: [(x * sx, y) + tuple(r) for x, y, *r in pts]
    for c in O['cusps'].values():
        c['tip'] = (c['tip'][0] * sx, c['tip'][1]); c['h'] = round(c['h'] * crown_k, 2)
    for rd in O['ridges']:
        rd['pts'] = [(x * sx, y, hgt * crown_k) for x, y, hgt in rd['pts']]
    O['grooves'] = [(px(pts), depth, w) for pts, depth, w in O['grooves']]
    O['supplemental'] = [(px(pts), depth) for pts, depth in O['supplemental']]
    O['pits'] = [((x * sx, y), depth, w) for (x, y), depth, w in O['pits']]
    L = S['landmarks']
    L['fossa'] = (L['fossa'][0] * sx, L['fossa'][1]); L['chamber'] = C['centre']
    return S


MAX_M2 = _derive_upper(MAX_M1, 'max_m2', 2, 'Maxillary right second molar',
                       dict(crown_length=7.3, root_length=12.8, crown_md=9.4, cervix_md=7.3, crown_fl=11.2, cervix_fl=10.35, cej_mesial=1.0, cej_distal=0.0),
                       seed=200, sx=0.91, kz=0.955, kx=0.82, lean=0.060, ky_b=0.82, ky_p=0.64, kw=0.97, crown_k=0.973)
MAX_M2['walls'].update(scale=(0.9065, 0.983), converge=(0.0, 0.075, 0.10))
MAX_M2['wall_features'] = [('groove', 'buccal', 0.45, 0.26, 3.9, 5.5, 0.50), ('groove', 'lingual', -1.15, 0.20, 4.3, 5.8, 0.50),
                           ('trunk', 'buccal', -0.10, 0.22, 0.9, 3.0, 1.0), ('trunk', 'mesial', -1.30, 0.20, 0.9, 3.2, 1.0),
                           ('trunk', 'distal', -0.50, 0.20, 0.9, 3.0, 1.0)]
MAX_M2['occlusal']['cusps'] = dict(
    MB=dict(tip=(2.75, 3.05), h=7.22, slope=0.90, ridge=(-0.60, -1.0), ridge_slope=0.62, round=0.95, enamel_tip=1.00),
    DB=dict(tip=(-1.75, 2.55), h=6.88, slope=0.95, ridge=(0.50, -0.86), ridge_slope=0.60, round=0.75, enamel_tip=1.10),
    ML=dict(tip=(1.15, -3.15), h=7.60, slope=0.86, ridge=(-0.20, 1.0), ridge_slope=0.66, round=1.15, enamel_tip=1.50),
    DL=dict(tip=(-2.70, -2.95), h=6.30, slope=1.02, ridge=(0.45, 0.9), ridge_slope=0.72, round=0.70, enamel_tip=1.15))
MAX_M2['occlusal']['ridges'] = [
    dict(pts=[(1.15, -3.15, 7.50), (0.50, -1.85, 6.72), (-0.25, -0.55, 6.08), (-0.95, 0.85, 6.18), (-1.75, 2.55, 6.85)], slope=0.72, round=0.6),
    dict(pts=[(3.95, 2.60, 6.30), (4.10, 0.30, 6.20), (3.65, -2.60, 6.35)], slope=0.95),
    dict(pts=[(-3.40, 2.00, 5.80), (-3.80, 0.20, 5.62), (-3.95, -1.60, 5.70)], slope=0.95)]
MAX_M2['furcation'] = dict(plane=(-4.446, -0.003, 0.104, 0.50, 2.4), centre=(0.1, -0.2), inset=0.18, blend=0.8, reach=1.5)
MAX_M2['enamel'] = dict(wall_l=1.76, wall_b=1.50, tip=1.25, incline=1.45, z0=4.5, z1=6.4, span=5.5, prox=0.22)
del MAX_M2['pulp']['canals']['mb2']                       # a second mesiobuccal canal is the minority in second molars
# The second molar's own pulp: a chamber narrower mesiodistally and set a little deeper, as its furcation is; the
# distobuccal orifice closer to the mesiobuccal and further palatal, so the three orifices make a flatter triangle;
# lower horns, the distolingual the smallest, as its cusp is.
MAX_M2['pulp']['chamber'].update(roof=0.62, floor=-1.25, half_md=(1.62, 1.32))
MAX_M2['pulp']['canals']['db'].update(
    xc=[(z, v + 0.32 * float(smoothstep(z, -4.2, -1.6))) for z, v in MAX_M2['pulp']['canals']['db']['xc']],
    yc=[(z, v + 0.22 * float(smoothstep(z, -4.2, -1.6))) for z, v in MAX_M2['pulp']['canals']['db']['yc']])
for _n in MAX_M2['pulp']['canals'].values():
    _n['top'] = -0.70
MAX_M2['pulp']['horns'] = [((a[0], a[1], a[2] - 0.22), (b[0], b[1], b[2] - 0.22 - _dz), ra - _dr, rb)
                           for (a, b, ra, rb), _dz, _dr in zip(MAX_M2['pulp']['horns'], (0.0, 0.10, 0.0, 0.40), (0.0, 0.02, 0.0, 0.08))]
MAX_M2['section'] = _section_upper(horn_x=(2.05 * 0.91, 1.25 * 0.91), floor=-1.25)
MAX_M2['landmarks'].update(trunk=dict(buccal=(0.0, 4.1), mesial=(2.9, -1.3), distal=(-2.9, -0.5)),
                           roots=dict(mb=(0.6, 6.0, -0.2, 6.6), db=(-6.3, -0.9, 0.9, 6.6), p=(-3.6, 3.2, -7.9, -2.2)),
                           canals=dict(mb=(0.5, 4.2, 1.6, 5.5), db=(-4.8, -0.9, 1.2, 5.0), p=(-2.4, 1.6, -7.0, -2.2)),
                           orifices=dict(mb=(0.9, 3.4, 1.4, 3.6), db=(-2.4, 0.2, 0.8, 3.2), p=(-2.2, 1.0, -3.8, -1.2)))

MAX_M3 = _derive_upper(MAX_M1, 'max_m3', 1, 'Maxillary right third molar',
                       dict(crown_length=6.85, root_length=11.1, crown_md=8.85, cervix_md=6.85, crown_fl=10.55, cervix_fl=9.95, cej_mesial=1.0, cej_distal=0.0),
                       seed=100, sx=0.86, kz=0.83, kx=0.58, lean=0.105, ky_b=0.62, ky_p=0.42, kw=0.95, crown_k=0.913)
MAX_M3['walls'].update(scale=(0.8534, 0.935), converge=(0.03, 0.13, 0.10))
for _k, _low in (('XM', [(-11.6, 0.50), (-11.0, 0.60), (-9.5, 1.40), (-8.0, 2.10), (-6.0, 2.93), (-4.0, 3.50), (-2.0, 3.87)]),
                 ('XD', [(-11.6, -2.50), (-11.0, -2.60), (-9.5, -3.05), (-8.0, -3.40), (-6.0, -3.63), (-4.0, -3.80), (-2.0, -3.92)]),
                 ('YB', [(-11.6, 2.00), (-11.0, 2.15), (-9.5, 2.80), (-8.0, 3.40), (-6.0, 4.05), (-4.0, 4.60), (-2.0, 4.97)]),
                 ('YL', [(-11.6, -2.60), (-11.0, -2.80), (-9.5, -3.50), (-8.0, -4.15), (-6.0, -4.70), (-4.0, -5.08), (-2.0, -5.24)])):
    MAX_M3['walls'][_k] = _low + [q for q in MAX_M1['walls'][_k] if q[0] >= 0.0]      # the fused roots taper as one body
MAX_M3['walls']['n'] = ([(-5.0, 2.5), (0, 2.5), (3, 2.6), (9.6, 2.6)], [(-5.0, 2.4), (0, 2.3), (3, 2.2), (9.6, 2.2)],
                        [(-5.0, 2.4), (0, 2.3), (3, 2.3), (9.6, 2.3)], [(-5.0, 2.5), (0, 2.4), (3, 2.3), (9.6, 2.3)])
MAX_M3['wall_features'] = [('groove', 'buccal', 0.40, 0.22, 3.6, 5.0, 0.50), ('groove', 'lingual', -1.30, 0.14, 4.2, 5.4, 0.50),
                           ('trunk', 'buccal', -0.50, 0.38, 2.0, 5.5, 0.9), ('trunk', 'mesial', -1.00, 0.32, 2.0, 5.5, 0.9),
                           ('trunk', 'distal', -0.50, 0.32, 2.0, 5.5, 0.9)]      # grooves that mark the three fused roots
MAX_M3['roots'] = []
MAX_M3['occlusal']['cusps'] = dict(
    MB=dict(tip=(2.50, 2.75), h=6.85, slope=0.92, ridge=(-0.60, -1.0), ridge_slope=0.64, round=0.95, enamel_tip=1.15),
    DB=dict(tip=(-1.60, 2.20), h=6.40, slope=1.00, ridge=(0.50, -0.86), ridge_slope=0.64, round=0.75, enamel_tip=1.15),
    ML=dict(tip=(0.95, -2.90), h=7.10, slope=0.84, ridge=(-0.20, 1.0), ridge_slope=0.66, round=1.20, enamel_tip=1.50),
    DL=dict(tip=(-2.35, -2.40), h=5.55, slope=1.10, ridge=(0.45, 0.9), ridge_slope=0.80, round=0.60, enamel_tip=1.15))
MAX_M3['occlusal']['ridges'] = [
    dict(pts=[(0.95, -2.90, 7.00), (0.40, -1.70, 6.32), (-0.25, -0.50, 5.75), (-0.90, 0.75, 5.80), (-1.60, 2.20, 6.30)], slope=0.72, round=0.6),
    dict(pts=[(3.60, 2.40, 5.95), (3.75, 0.30, 5.85), (3.30, -2.40, 5.95)], slope=0.95),
    dict(pts=[(-3.05, 1.70, 5.40), (-3.40, 0.10, 5.25), (-3.40, -1.40, 5.30)], slope=0.95)]
MAX_M3['occlusal']['supplemental'] = MAX_M3['occlusal']['supplemental'] + [      # a wrinkled table: extra supplemental grooves
    ([(1.20, 0.30), (1.10, 1.30), (1.35, 1.95)], 0.08), ([(-0.30, -0.10), (0.25, -1.10), (0.35, -1.90)], 0.08),
    ([(2.40, 0.22), (2.90, 1.00), (2.85, 1.70)], 0.07), ([(-1.90, -1.20), (-1.50, -1.90), (-1.55, -2.40)], 0.07),
    ([(0.50, 1.60), (0.05, 1.05), (-0.45, 0.90)], 0.06)]
MAX_M3['furcation'] = dict(plane=(-30.0, 0.0, 0.0, 0.0, 1.0), centre=(0.0, 0.0), inset=0.0, apex=(-0.85, -0.30, -11.1, 1.1, 1.3, 0.6))   # roots fused to the apex
MAX_M3['morph'] = (1.0, 4.5)
MAX_M3['cej'] = dict(mesial=0.60, distal=0.15, lingual=0.10, dips=[])
MAX_M3['enamel'] = dict(wall_l=1.78, wall_b=1.60, tip=1.25, incline=1.48, z0=4.4, z1=6.0, span=5.2, prox=0.22)
# Canals of the fused roots: three separate canals that stay inside the root body, draw together towards its apex
# and end side by side just short of it.
MAX_M3['pulp']['canals'] = dict(
    mb=dict(xc=[(-10.4, -0.45), (-9.0, 0.05), (-8.0, 0.40), (-6.0, 0.75), (-4.0, 1.15), (-2.5, 1.42), (-1.4, 1.48), (0.5, 1.45)],
            yc=[(-10.4, 0.45), (-9.0, 0.95), (-8.0, 1.25), (-6.0, 1.60), (-4.0, 1.80), (-2.5, 1.75), (-1.4, 1.58), (0.5, 1.45)],
            r_bl=[(-10.4, 0.13), (-9.9, 0.135), (-8.9, 0.17), (-6.5, 0.25), (-4.0, 0.30), (-2.5, 0.35), (-1.6, 0.41), (0.4, 0.43)],
            r_md=[(-10.4, 0.10), (-9.9, 0.10), (-8.9, 0.12), (-6.5, 0.15), (-4.0, 0.19), (-2.5, 0.24), (-1.6, 0.32), (0.4, 0.34)], top=-0.60, bottom=-10.4),
    db=dict(xc=[(-10.2, -1.32), (-9.0, -1.56), (-8.0, -1.62), (-6.0, -1.52), (-4.0, -1.30), (-2.5, -1.00), (-1.4, -0.68), (0.5, -0.50)],
            yc=[(-10.2, 0.60), (-9.0, 1.00), (-8.0, 1.28), (-6.0, 1.50), (-4.0, 1.62), (-2.5, 1.55), (-1.4, 1.38), (0.5, 1.25)],
            r_bl=[(-10.2, 0.11), (-9.7, 0.11), (-8.7, 0.12), (-6.2, 0.16), (-4.0, 0.21), (-2.5, 0.26), (-1.6, 0.32), (0.4, 0.33)],
            r_md=[(-10.2, 0.10), (-9.7, 0.10), (-8.7, 0.105), (-6.2, 0.13), (-4.0, 0.18), (-2.5, 0.23), (-1.6, 0.29), (0.4, 0.30)], top=-0.60, bottom=-10.2),
    p=dict(xc=[(-10.5, -1.10), (-8.0, -0.60), (-6.0, -0.40), (-4.0, -0.38), (-2.5, -0.40), (-1.4, -0.40), (0.5, -0.38)],
           yc=[(-10.5, -1.05), (-9.0, -1.85), (-8.0, -2.20), (-6.0, -2.40), (-4.0, -2.40), (-2.5, -2.15), (-1.4, -1.85), (0.5, -1.65)],
           r_md=[(-10.5, 0.16), (-10.0, 0.165), (-9.0, 0.20), (-6.5, 0.34), (-4.0, 0.46), (-2.5, 0.52), (-1.6, 0.59), (0.4, 0.61)],
           r_bl=[(-10.5, 0.14), (-10.0, 0.145), (-9.0, 0.16), (-6.5, 0.23), (-4.0, 0.31), (-2.5, 0.37), (-1.6, 0.45), (0.4, 0.47)], top=-0.60, bottom=-10.5))
MAX_M3['pulp']['chamber'].update(roof=0.70, floor=-1.15, half_md=(1.50, 1.28), half_bl=(2.15, 2.25))
MAX_M3['pulp']['horns'] = [((a[0], a[1], a[2] - 0.20), (b[0], b[1], b[2] - 0.20 - _dz), ra - _dr, rb)
                           for (a, b, ra, rb), _dz, _dr in zip(MAX_M3['pulp']['horns'], (0.0, 0.10, 0.0, 0.25), (0.04, 0.06, 0.04, 0.08))]
MAX_M3['section_z'] = (4.6, 0.4, -2.0, -6.5, -9.0)
MAX_M3['section'] = _section_upper(horn_x=(1.45, -0.38), horn_y=1.45, floor=-1.15)
MAX_M3['landmarks'].update(trunk={}, furcation=None, roots={},
                           canals=dict(mb=(-0.88, 4.0, 0.15, 5.5), db=(-5.0, -0.88, 0.2, 5.0), p=(-3.0, 1.6, -7.0, -0.6)),
                           orifices=dict(mb=(0.5, 3.2, 0.6, 3.6), db=(-2.4, 0.3, 0.5, 3.2), p=(-2.2, 1.0, -3.8, -0.8)))



# ================================================================================================
# Mandibular second molar (#31): four cusps, grooves that cross at the central pit, two roots that
# are closer together and more parallel than the first molar's and incline distally, the mesial one
# curving distally through its apical half; three separate canals.
MAN_M2 = dict(
    info=_info('man_m2', 31, 'Mandibular right second molar', 'lower', crown_length=7.3, root_length=13.4, crown_md=10.65,
               cervix_md=8.5, crown_fl=9.95, cervix_fl=8.9, cej_mesial=1.0, cej_distal=0.0),
    seed=3100, lo=(-6.3, -5.9, -14.3), hi=(6.1, 5.8, 9.2),
    walls=dict(
        XM=[(-4.5, 3.85), (-3.0, 3.98), (-1.5, 4.10), (0.0, 4.22), (1.0, 4.50), (2.5, 4.88), (4.0, 5.12), (5.1, 5.20), (6.1, 5.06),
            (6.9, 4.82), (7.8, 4.45), (9.5, 4.15)],
        XD=[(-4.5, -4.10), (-3.0, -4.14), (-1.5, -4.18), (0.0, -4.24), (1.0, -4.55), (2.5, -5.00), (3.9, -5.30), (4.6, -5.36),
            (5.6, -5.22), (6.4, -4.92), (7.3, -4.40), (9.5, -3.85)],
        YB=[(-4.5, 4.05), (-2.0, 4.20), (0.0, 4.32), (0.8, 4.72), (1.8, 4.90), (3.0, 4.75), (4.5, 4.30), (6.0, 3.65), (7.0, 3.15),
            (7.3, 3.00), (8.0, 2.65), (9.5, 2.10)],
        YL=[(-4.5, -4.20), (-2.0, -4.38), (0.0, -4.50), (1.0, -4.60), (2.5, -4.85), (4.0, -5.02), (5.3, -4.95), (6.3, -4.70),
            (7.3, -4.25), (8.3, -3.70), (9.5, -3.20)],
        converge=(0.045, 0.065, 0.0), half_bl=5.0, half_md=5.3, scale=(1.0, 0.988),
        mu=[(-4.5, 0.50), (0, 0.51), (3, 0.56), (9.5, 0.58)], lam=[(-4.5, 0.50), (0, 0.50), (3, 0.54), (9.5, 0.54)],
        n=([(-4.5, 2.6), (0, 2.7), (3, 2.9), (9.5, 2.9)], [(-4.5, 2.6), (0, 2.6), (3, 2.7), (9.5, 2.7)],
           [(-4.5, 2.6), (0, 2.6), (3, 2.7), (9.5, 2.8)], [(-4.5, 2.6), (0, 2.7), (3, 2.75), (9.5, 2.75)])),
    wall_features=[
        ('groove', 'buccal', 0.20, 0.30, 3.7, 5.5, 0.50), ('pit', 'buccal', 0.20, 3.85, 0.20, 0.42),
        ('groove', 'lingual', 0.15, 0.24, 5.2, 6.8, 0.50),
        ('trunk', 'buccal', -0.10, 0.25, 0.9, 3.0, 1.0), ('trunk', 'lingual', -0.10, 0.25, 0.9, 3.2, 1.0)],
    occlusal=dict(
        cusps=dict(
            MB=dict(tip=(2.65, 2.45), h=7.30, slope=0.86, ridge=(-0.45, -1.0), ridge_slope=0.56, round=0.8, enamel_tip=1.20),
            DB=dict(tip=(-2.45, 2.50), h=7.05, slope=0.86, ridge=(0.45, -1.0), ridge_slope=0.52, round=0.8, enamel_tip=1.20),
            ML=dict(tip=(2.60, -2.95), h=8.00, slope=0.92, ridge=(-0.50, 1.0), ridge_slope=0.64, round=0.7, enamel_tip=1.00),
            DL=dict(tip=(-2.50, -2.95), h=7.60, slope=0.92, ridge=(0.50, 1.0), ridge_slope=0.60, round=0.7, enamel_tip=1.00)),
        ridges=[dict(pts=[(4.75, 2.20, 6.75), (4.90, -0.30, 6.70), (4.70, -2.80, 6.65)], slope=0.95),
                dict(pts=[(-4.85, 2.00, 6.35), (-5.00, -0.40, 6.25), (-4.70, -2.80, 6.30)], slope=0.95)],
        grooves=[([(3.95, -0.30), (2.60, -0.22), (1.30, -0.15), (0.10, -0.25), (-1.20, -0.20), (-2.50, -0.30), (-3.95, -0.40)], 0.28, 0.23),
                 ([(0.10, -0.25), (0.15, 1.20), (0.20, 2.50), (0.20, 3.50), (0.20, 5.10)], 0.27, 0.25),
                 ([(0.10, -0.25), (0.10, -1.60), (0.12, -2.90), (0.15, -3.90), (0.15, -5.50)], 0.25, 0.24)],
        supplemental=[([(3.85, -0.30), (4.30, 0.70), (4.40, 1.40)], 0.11), ([(3.85, -0.30), (4.30, -1.30), (4.30, -2.00)], 0.11),
                      ([(3.85, -0.30), (4.60, -0.35), (5.30, -0.40)], 0.07), ([(-3.85, -0.40), (-4.30, 0.50), (-4.40, 1.20)], 0.10),
                      ([(-3.85, -0.40), (-4.30, -1.30), (-4.25, -2.00)], 0.10), ([(-3.85, -0.40), (-4.60, -0.45), (-5.35, -0.50)], 0.07),
                      ([(2.60, -0.22), (3.00, 0.75), (3.10, 1.50)], 0.11), ([(1.30, -0.15), (1.60, 0.80), (1.70, 1.55)], 0.10),
                      ([(2.60, -0.22), (3.00, -1.20), (3.10, -2.00)], 0.11), ([(1.30, -0.15), (1.50, -1.20), (1.45, -2.05)], 0.10),
                      ([(-1.20, -0.20), (-1.50, 0.80), (-1.60, 1.50)], 0.10), ([(-2.50, -0.30), (-2.95, 0.70), (-3.05, 1.40)], 0.10),
                      ([(-1.20, -0.20), (-1.45, -1.20), (-1.45, -2.00)], 0.10), ([(-2.50, -0.30), (-2.90, -1.25), (-2.95, -2.00)], 0.10),
                      ([(0.15, 1.20), (0.75, 1.65), (1.10, 1.95)], 0.07), ([(0.15, 1.20), (-0.45, 1.65), (-0.80, 1.95)], 0.07),
                      ([(0.10, -1.60), (0.70, -2.05), (1.05, -2.30)], 0.06), ([(0.10, -1.60), (-0.50, -2.05), (-0.85, -2.30)], 0.06)],
        pits=[((0.10, -0.25), 0.14, 0.55), ((3.85, -0.30), 0.17, 0.50), ((-3.85, -0.40), 0.16, 0.50)]),
    roots=[
        dict(name='mesial', cx=[(0.0, 2.20), (-2.0, 2.15), (-4.0, 2.10), (-6.0, 1.98), (-8.0, 1.70), (-10.0, 1.28), (-12.0, 0.74), (-13.4, 0.38), (-14.3, 0.34)],
             a=[(0.0, 2.20), (-2.0, 2.05), (-4.0, 1.90), (-6.0, 1.75), (-8.0, 1.50), (-10.0, 1.275), (-12.0, 0.975), (-13.4, 0.75), (-14.3, 0.72)],
             cy=[(0.0, -0.05), (-14.3, -0.05)],
             b=[(0.0, 4.30), (-2.0, 4.15), (-4.0, 3.95), (-6.0, 3.70), (-8.0, 3.40), (-10.0, 2.95), (-12.0, 2.35), (-13.4, 1.60), (-14.3, 1.50)],
             n=(2.6, 2.3, 2.3, 2.6), hollows=[((-1.0, 0.0), 0.60, 4.2, 6.0, 10.5, 12.6), ((1.0, 0.0), 0.26, 3.6, 5.5, 10.5, 12.6)],
             apex=(0.40, -0.05, -13.4, 0.78, 1.5, 0.30)),
        dict(name='distal', cx=[(0.0, -2.225), (-2.0, -2.275), (-4.0, -2.34), (-6.0, -2.58), (-8.0, -2.82), (-10.0, -3.02), (-11.85, -3.12), (-12.96, -3.12), (-14.3, -3.12)],
             a=[(0.0, 2.075), (-2.0, 2.025), (-4.0, 1.975), (-6.0, 1.75), (-8.0, 1.575), (-10.0, 1.425), (-11.85, 1.22), (-12.96, 0.82), (-14.3, 0.75)],
             cy=[(0.0, -0.10), (-14.3, -0.10)],
             b=[(0.0, 4.20), (-2.0, 4.00), (-4.0, 3.70), (-6.0, 3.30), (-8.0, 2.95), (-10.0, 2.50), (-11.85, 1.95), (-12.96, 1.45), (-14.3, 1.40)],
             n=(2.2, 2.4, 2.4, 2.2), hollows=[((1.0, 0.0), 0.22, 4.2, 6.0, 9.5, 11.85)],
             apex=(-3.15, -0.10, -12.96, 0.72, 1.6, 0.40))],        # 13.0 mm: the length both standard tables give
    # furcation entrances 3.5 mm (buccal) and 4.0 mm (lingual) below the cervical line
    furcation=dict(plane=(-3.772, 0.0, 0.0617, 0.40, 2.4), centre=(0.0, -0.1), inset=0.18, blend=0.8, reach=1.5),
    morph=(0.8, 3.3), root_blend=0.30, rim=0.60,
    cej=dict(mesial=0.52, distal=0.0, lingual=0.70, dips=[(0.0, 0.30, 1.0, 1.0, 0.8)]),
    perikymata=0.0012, scallop=0.007,
    enamel=dict(wall_l=1.24, wall_b=1.62, tip=1.25, incline=1.92, z0=4.6, z1=6.3, span=5.5, prox=0.16),
    pulp=dict(
        chamber=dict(centre=(0.15, -0.05), half_md=(2.20, 2.40), half_bl=(1.50, 1.50), md_by_y=0.0, bl_by_x=0.09, n=2.5,
                     roof=0.92, floor=-0.45, floor_drop=0.40, floor_margin=0.40,
                     floor_grooves=[((1.90, 1.22), (1.90, -1.32), 0.14, 0.40), ((1.90, -0.05), (-1.55, -0.10), 0.08, 0.40)]),
        horns=[((1.70, 1.15, 0.70), (2.25, 1.90, 3.10), 0.66, 0.15), ((1.65, -1.30, 0.70), (2.20, -2.15, 3.35), 0.66, 0.15),
               ((-0.90, 1.05, 0.70), (-1.70, 1.85, 2.50), 0.60, 0.15), ((-1.20, -1.15, 0.70), (-1.90, -2.10, 2.75), 0.60, 0.15)],
        canals=dict(
            mb=dict(xc=[(-12.9, 0.45), (-11.0, 1.02), (-9.0, 1.55), (-7.0, 1.90), (-5.0, 2.04), (-3.0, 2.02), (-1.2, 1.90), (0.5, 1.85)],
                    yc=[(-12.9, 0.80), (-11.0, 1.10), (-8.0, 1.45), (-4.0, 1.55), (-2.5, 1.42), (-1.2, 1.25), (0.5, 1.20)],
                    r_bl=[(-12.9, 0.19), (-12.4, 0.20), (-11.4, 0.21), (-8.4, 0.30), (-5.0, 0.33), (-3.0, 0.36), (-1.6, 0.40), (-0.6, 0.45), (0.4, 0.46)],
                    r_md=[(-12.9, 0.105), (-12.4, 0.11), (-11.4, 0.13), (-8.4, 0.16), (-5.0, 0.21), (-3.0, 0.24), (-1.6, 0.30), (-0.6, 0.40), (0.4, 0.41)],
                    top=0.10, bottom=-12.9),
            ml=dict(xc=[(-12.9, 0.45), (-11.0, 1.02), (-9.0, 1.55), (-7.0, 1.90), (-5.0, 2.04), (-3.0, 2.02), (-1.2, 1.90), (0.5, 1.85)],
                    yc=[(-12.9, -0.90), (-11.0, -1.20), (-8.0, -1.55), (-4.0, -1.65), (-2.5, -1.52), (-1.2, -1.35), (0.5, -1.30)],
                    r_bl=[(-12.9, 0.19), (-12.4, 0.19), (-11.4, 0.22), (-8.4, 0.30), (-5.0, 0.33), (-3.0, 0.36), (-1.6, 0.40), (-0.6, 0.45), (0.4, 0.46)],
                    r_md=[(-12.9, 0.11), (-12.4, 0.12), (-11.4, 0.12), (-8.4, 0.17), (-5.0, 0.21), (-3.0, 0.24), (-1.6, 0.30), (-0.6, 0.40), (0.4, 0.41)],
                    top=0.10, bottom=-12.9),
            distal=dict(xc=[(-12.46, -3.14), (-10.0, -3.04), (-8.0, -2.84), (-6.0, -2.58), (-4.0, -2.30), (-2.0, -1.92), (-0.6, -1.55), (0.5, -1.46)],
                        yc=[(-12.46, -0.10), (0.5, -0.10)],
                        r_bl=[(-12.46, 0.22), (-11.96, 0.23), (-10.96, 0.25), (-7.6, 0.50), (-5.0, 0.70), (-3.0, 0.80), (-1.6, 0.88), (-0.6, 0.90), (0.4, 0.90)],
                        r_md=[(-12.46, 0.17), (-11.96, 0.175), (-10.96, 0.18), (-7.6, 0.29), (-5.0, 0.33), (-3.0, 0.36), (-1.6, 0.42), (-0.6, 0.50), (0.4, 0.50)],
                        top=0.10, bottom=-12.46)),
        wall=[(-14.3, 0.28), (-12.9, 0.40), (-11.0, 0.62), (-7.0, 0.85), (-2.0, 1.0), (10, 1.0)]),
    section=_section_lower(distal_via=(0.9, 0.3, 0.45, -1.6)), section_z=(5.0, 0.4, -1.5, -6.0, -10.0),
    landmarks=dict(fossa=(0.10, -0.25), chamber=(0.15, -0.05), furcation=(0.0, -0.1),
                   trunk=dict(buccal=(0.0, 3.6), lingual=(0.0, -3.8)),
                   roots=dict(mesial=(-0.5, 6.1, -5.9, 5.8), distal=(-6.3, -0.9, -5.9, 5.8)),
                   canals=dict(mb=(-0.3, 6.0, 0.12, 5.8), ml=(-0.3, 6.0, -5.9, -0.22), distal=(-6.3, -0.9, -5.9, 5.8)),
                   orifices=dict(mb=(0.6, 6.0, 0.12, 5.8), ml=(0.6, 6.0, -5.9, -0.22), distal=(-6.3, -0.6, -5.9, 5.8))),
)

# Mandibular third molar (#32): a smaller, more rounded second molar with a wrinkled occlusal table and
# short roots that stay joined for half their length, lie close together and curve distally.
MAN_M3 = copy.deepcopy(MAN_M2)
MAN_M3['info'] = _info('man_m3', 32, 'Mandibular right third molar', 'lower', crown_length=7.2, root_length=11.4, crown_md=10.4,
                       cervix_md=8.3, crown_fl=9.7, cervix_fl=8.9, cej_mesial=1.0, cej_distal=0.0)
MAN_M3['seed'] = 3200
MAN_M3['section'] = _section_lower()
MAN_M3['walls'].update(scale=(1.002, 0.962), converge=(0.07, 0.12, 0.0))
MAN_M3['walls']['n'] = ([(-4.5, 2.5), (0, 2.5), (3, 2.55), (9.5, 2.55)], [(-4.5, 2.4), (0, 2.3), (3, 2.25), (9.5, 2.25)],
                        [(-4.5, 2.4), (0, 2.3), (3, 2.3), (9.5, 2.3)], [(-4.5, 2.5), (0, 2.5), (3, 2.5), (9.5, 2.5)])
MAN_M3['wall_features'] = [('groove', 'buccal', 0.10, 0.24, 3.8, 5.4, 0.50), ('groove', 'lingual', 0.05, 0.18, 5.2, 6.6, 0.50),
                           ('trunk', 'buccal', -0.50, 0.45, 2.0, 5.5, 0.9), ('trunk', 'lingual', -0.50, 0.45, 2.0, 5.5, 0.9)]   # grooves that mark the two fused roots
MAN_M3['occlusal']['cusps'] = dict(
    MB=dict(tip=(2.45, 2.15), h=7.10, slope=0.86, ridge=(-0.45, -1.0), ridge_slope=0.56, round=0.9, enamel_tip=1.20),
    DB=dict(tip=(-2.20, 2.10), h=6.72, slope=0.88, ridge=(0.45, -1.0), ridge_slope=0.54, round=0.9, enamel_tip=1.20),
    ML=dict(tip=(2.40, -2.70), h=7.75, slope=0.92, ridge=(-0.50, 1.0), ridge_slope=0.64, round=0.8, enamel_tip=1.00),
    DL=dict(tip=(-2.20, -2.55), h=7.20, slope=0.94, ridge=(0.50, 1.0), ridge_slope=0.62, round=0.8, enamel_tip=1.00))
MAN_M3['occlusal']['ridges'] = [dict(pts=[(4.50, 1.95, 6.60), (4.65, -0.30, 6.55), (4.45, -2.55, 6.50)], slope=0.95),
                                dict(pts=[(-4.45, 1.60, 6.10), (-4.65, -0.40, 6.00), (-4.35, -2.35, 6.05)], slope=0.95)]
MAN_M3['occlusal']['grooves'] = [
    ([(3.70, -0.30), (2.45, -0.15), (1.25, -0.30), (0.05, -0.20), (-1.15, -0.35), (-2.35, -0.25), (-3.65, -0.40)], 0.26, 0.23),
    ([(0.05, -0.20), (0.15, 1.10), (0.10, 2.30), (0.10, 3.30), (0.10, 4.90)], 0.25, 0.25),
    ([(0.05, -0.20), (-0.05, -1.50), (0.05, -2.70), (0.05, -3.70), (0.05, -5.30)], 0.22, 0.24)]
MAN_M3['occlusal']['pits'] = [((0.05, -0.20), 0.14, 0.55), ((3.60, -0.30), 0.17, 0.50), ((-3.55, -0.40), 0.16, 0.50)]
MAN_M3['occlusal']['supplemental'] = [(([(x * 0.93, y * 0.92) for x, y in pts]), depth) for pts, depth in MAN_M2['occlusal']['supplemental']] + [
    ([(1.25, -0.30), (0.75, 0.55), (0.80, 1.20)], 0.08), ([(-1.15, -0.35), (-0.65, 0.50), (-0.75, 1.15)], 0.08),
    ([(1.25, -0.30), (0.80, -1.10), (0.85, -1.75)], 0.08), ([(-1.15, -0.35), (-0.70, -1.15), (-0.75, -1.75)], 0.08),
    ([(2.45, -0.15), (2.20, 0.70), (2.30, 1.30)], 0.06), ([(-2.35, -0.25), (-2.10, -1.05), (-2.20, -1.60)], 0.06)]
MAN_M3['occlusal']['crenulation'] = (0.028, 0.010)
for _k, _low in (('XM', [(-12.0, 0.50), (-11.4, 0.62), (-10.0, 1.54), (-8.0, 2.67), (-6.0, 3.38), (-4.0, 3.85), (-2.0, 4.10)]),
                 ('XD', [(-12.0, -2.90), (-11.4, -2.97), (-10.0, -3.59), (-8.0, -4.20), (-6.0, -4.40), (-4.0, -4.40), (-2.0, -4.34)]),
                 ('YB', [(-12.0, 1.40), (-11.4, 1.53), (-10.0, 2.35), (-8.0, 3.17), (-6.0, 3.68), (-4.0, 4.04), (-2.0, 4.22)]),
                 ('YL', [(-12.0, -1.50), (-11.4, -1.64), (-10.0, -2.45), (-8.0, -3.27), (-6.0, -3.83), (-4.0, -4.19), (-2.0, -4.40)])):
    MAN_M3['walls'][_k] = _low + [q for q in MAN_M2['walls'][_k] if q[0] >= 0.0]      # the fused roots taper as one body
MAN_M3['roots'] = []
MAN_M3['furcation'] = dict(plane=(-30.0, 0.0, 0.0, 0.0, 1.0), centre=(0.0, 0.0), inset=0.0, apex=(-1.15, -0.05, -11.4, 1.25, 1.2, 0.5))
MAN_M3['morph'] = (1.0, 4.2)
MAN_M3['cej'] = dict(mesial=0.50, distal=0.0, lingual=0.60, dips=[])
MAN_M3['walls']['YB'] = [(z_, v_ + (0.10 if -2.5 < z_ < 1.5 else 0.0)) for z_, v_ in MAN_M3['walls']['YB']]      # a fuller cervix
MAN_M3['walls']['YL'] = [(z_, v_ - (0.12 if -2.5 < z_ < 1.5 else 0.0)) for z_, v_ in MAN_M3['walls']['YL']]
MAN_M3['enamel'] = dict(wall_l=1.26, wall_b=1.64, tip=1.25, incline=1.84, z0=4.5, z1=6.1, span=5.4, prox=0.16)
_P3 = MAN_M3['pulp']
_P3['chamber'].update(centre=(0.10, -0.05), half_md=(2.05, 2.20), roof=0.85, floor=-0.75, floor_grooves=[((1.70, -0.05), (-1.42, -0.10), 0.10, 0.40)])
_P3['horns'] = [((1.55, 1.05, 0.60), (2.05, 1.65, 3.00), 0.64, 0.15), ((1.50, -1.20, 0.60), (2.00, -1.95, 3.20), 0.64, 0.15),
                ((-0.85, 0.95, 0.60), (-1.50, 1.55, 2.40), 0.58, 0.15), ((-1.10, -1.05, 0.60), (-1.65, -1.80, 2.60), 0.58, 0.15)]
# Canals of the fused roots: a mesial ribbon and a distal oval canal, separate, that draw together towards the single
# apex and end side by side just short of it.
_P3['canals'] = dict(
    mesial=dict(xc=[(-10.8, -0.55), (-9.5, 0.05), (-8.0, 0.70), (-6.0, 1.30), (-4.0, 1.60), (-2.0, 1.72), (-0.6, 1.72), (0.5, 1.70)],
                yc=[(-10.9, -0.05), (0.5, -0.05)],
                r_bl=[(-10.9, 0.22), (-10.4, 0.24), (-9.4, 0.30), (-6.9, 0.60), (-4.5, 0.90), (-2.5, 1.10), (-1.2, 1.20), (0.4, 1.20)],
                r_md=[(-10.9, 0.13), (-10.4, 0.135), (-9.4, 0.15), (-6.9, 0.20), (-4.5, 0.26), (-2.5, 0.32), (-1.2, 0.40), (0.4, 0.40)],
                top=-0.20, bottom=-10.8),
    distal=dict(xc=[(-10.6, -1.80), (-9.0, -2.20), (-7.5, -2.45), (-6.0, -2.45), (-4.0, -2.20), (-2.0, -1.75), (-0.6, -1.45), (0.5, -1.40)],
                yc=[(-10.6, -0.10), (0.5, -0.10)],
                r_bl=[(-10.6, 0.20), (-10.1, 0.21), (-9.1, 0.24), (-6.6, 0.45), (-4.0, 0.62), (-2.5, 0.75), (-1.2, 0.85), (0.4, 0.85)],
                r_md=[(-10.6, 0.15), (-10.1, 0.155), (-9.1, 0.17), (-6.6, 0.26), (-4.0, 0.32), (-2.5, 0.36), (-1.2, 0.45), (0.4, 0.45)],
                top=-0.20, bottom=-10.6))
_P3['wall'] = [(-12.3, 0.28), (-11.0, 0.40), (-9.4, 0.60), (-6.0, 0.85), (-2.0, 1.0), (10, 1.0)]
MAN_M3['section'] = _section_lower(horn_y=1.05)
MAN_M3['section_z'] = (5.0, 0.4, -2.0, -6.5, -9.0)
MAN_M3['landmarks'] = dict(fossa=(0.05, -0.20), chamber=(0.10, -0.05), furcation=None,
                           trunk={}, roots={},
                           canals=dict(mesial=(-0.6, 6.0, -5.9, 5.8), distal=(-6.3, -1.2, -5.9, 5.8)),
                           orifices=dict(mesial=(0.6, 6.0, -5.9, 5.8), distal=(-6.3, -0.6, -5.9, 5.8)))

SPECS = {'max_m1': MAX_M1, 'max_m2': MAX_M2, 'max_m3': MAX_M3, 'man_m2': MAN_M2, 'man_m3': MAN_M3}
