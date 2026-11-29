"""Designed premolars, from textbook form and dimensions: maxillary first (#5) and second (#4),
mandibular first (#28) and second (#29). build(h, variant)."""
import numpy as np
from toothgen import (Grid, Loft, curve, bump, smoothstep, smin, smax, dome, to_distance, tissues, noise1d, F32)
import kit as K


def _info(key, universal, name, arch, **targets):
    return dict(key=key, family='premolar', universal=universal, arch=arch, name=name, targets=targets)


# ------------------------------------------------------------------------------------------------
# Single-rooted premolars. Outlines are (height, coordinate) control points: XM/XD the mesial and
# distal outlines of the buccal view, YF/YL the buccal and lingual outlines of the proximal view.

MAX_PM2 = dict(
    info=_info('max_pm2', 4, 'Maxillary right second premolar', 'upper', crown_length=8.1, root_length=14.0, crown_md=6.8,
               cervix_md=4.85, crown_fl=9.0, cervix_fl=8.05, cej_mesial=1.0, cej_distal=0.0),
    seed=400, H=8.1, R=14.0, lo=(-4.6, -5.5), hi=(4.6, 5.4),
    XM=[(-14.0, -0.25), (-13.3, 0.35), (-12.0, 0.75), (-11.0, 0.98), (-8.0, 1.45), (-5.0, 1.85), (-2.5, 2.15), (0.0, 2.42), (1.5, 2.85),
        (3.0, 3.22), (4.5, 3.38), (5.4, 3.42), (6.3, 3.36), (7.2, 3.20), (9.2, 3.00)],
    XD=[(-14.0, -1.35), (-13.3, -1.72), (-12.0, -1.96), (-11.0, -2.08), (-8.0, -2.20), (-5.0, -2.30), (-2.5, -2.35), (0.0, -2.42), (1.5, -2.85),
        (3.0, -3.22), (4.4, -3.38), (5.1, -3.40), (6.0, -3.33), (7.0, -3.15), (9.2, -2.95)],
    YF=[(-14.0, 0.60), (-13.3, 1.20), (-12.0, 1.75), (-11.0, 2.10), (-8.0, 2.85), (-5.0, 3.40), (-2.5, 3.78), (0.0, 4.00), (1.0, 4.30),
        (2.3, 4.45), (3.5, 4.38), (5.0, 4.05), (6.5, 3.60), (7.6, 3.25), (8.1, 3.10), (9.2, 2.80)],
    YL=[(-14.0, -0.60), (-13.3, -1.20), (-12.0, -1.75), (-11.0, -2.10), (-8.0, -2.85), (-5.0, -3.42), (-2.5, -3.82), (0.0, -4.05), (1.5, -4.38),
        (3.0, -4.52), (4.2, -4.55), (5.5, -4.35), (6.8, -3.90), (7.7, -3.50), (9.2, -2.90)],
    n_b=[(-14, 2.0), (-6, 2.1), (0, 2.2), (3, 2.35), (9.2, 2.35)], n_l=[(-14, 2.0), (-6, 2.1), (0, 2.15), (3, 2.25), (9.2, 2.25)],
    converge=0.05, half_bl=4.5, rim=0.50, shrink=(0.0, 0.012),
    cusps=dict(B=dict(tip=(0.15, 2.65), h=8.10, slope=0.90, ridge=(0.0, -1.0), ridge_slope=0.78, stretch=(1.25, 1.0), ridge_full=0.18),
               L=dict(tip=(0.35, -2.75), h=7.72, slope=0.85, ridge=(0.0, 1.0), ridge_slope=0.66, stretch=(1.25, 1.0), ridge_full=0.18)),
    ridges=[dict(pts=[(0.15, 2.75, 8.00), (1.5, 2.72, 7.36), (2.45, 2.25, 6.82), (2.80, 0.9, 6.70), (2.80, -0.4, 6.65), (2.75, -1.5, 6.72),
                      (2.30, -2.4, 6.95), (1.40, -2.85, 7.30), (0.35, -2.92, 7.55), (-0.8, -2.90, 7.28), (-2.20, -2.45, 6.85), (-2.70, -1.5, 6.58),
                      (-2.75, -0.3, 6.50), (-2.75, 0.9, 6.55), (-2.40, 2.25, 6.72), (-1.10, 2.72, 7.22)], slope=0.95, closed=True, smooth=90)],
    grooves=[([(1.10, -0.10), (0.4, -0.05), (-0.4, -0.12), (-1.10, -0.10)], 0.24, 0.22)],
    supplemental=[([(1.10, -0.10), (1.80, 0.70), (2.00, 1.40)], 0.10), ([(1.10, -0.10), (1.75, -0.90), (1.85, -1.60)], 0.10),
                  ([(-1.10, -0.10), (-1.75, 0.70), (-1.95, 1.40)], 0.10), ([(-1.10, -0.10), (-1.70, -0.90), (-1.80, -1.60)], 0.10),
                  ([(0.40, -0.05), (0.62, 0.80), (0.55, 1.45)], 0.07), ([(-0.40, -0.12), (-0.65, -0.90), (-0.60, -1.55)], 0.07),
                  ([(0.40, -0.05), (0.55, -0.85), (0.45, -1.40)], 0.05), ([(-0.40, -0.12), (-0.60, 0.75), (-0.50, 1.35)], 0.05),
                  ([(1.10, -0.10), (2.00, -0.15), (2.70, -0.20)], 0.05), ([(-1.10, -0.10), (-1.95, -0.15), (-2.65, -0.20)], 0.05)],
    pits=[((1.10, -0.10), 0.14, 0.42), ((-1.10, -0.10), 0.14, 0.42)],
    apex=(-0.80, 0.0, 0.75, 1.3, 0.45), cej=(1.02, 0.32, 0.0), root_grooves=(0.22, 0.32, 2.0, 4.5, 9.5, 12.5, 0.26),
    enamel=dict(wall_l=1.12, wall_b=1.00, tip=(1.00, 1.30), incline=1.32, z0=4.3, z1=6.0, span=6.0, prox=(0.10, 0.10)), perikymata=0.0015, scallop=0.006,
    pulp=dict(xc=[(-14.0, -0.78), (-11.0, -0.52), (-8.0, -0.28), (-4.0, -0.10), (0.0, 0.0), (5.0, 0.0)],
              yc=[(-14.0, 0.0), (0.0, -0.02), (5.0, -0.02)],
              rx=[(-13.45, 0.11), (-13.0, 0.12), (-12.0, 0.14), (-11.0, 0.17), (-9.0, 0.22), (-7.0, 0.29), (-5.0, 0.36), (-3.0, 0.44),
                  (-1.5, 0.52), (0.0, 0.60), (1.2, 0.66), (2.4, 0.68), (3.5, 0.60)],
              ry=[(-13.45, 0.15), (-13.0, 0.18), (-12.0, 0.25), (-11.0, 0.33), (-9.0, 0.48), (-7.0, 0.65), (-5.0, 0.84), (-3.0, 1.05),
                  (-1.5, 1.30), (0.0, 1.52), (1.0, 1.62), (2.4, 1.55), (3.5, 1.30)],
              waist=[(-14.0, 1.0), (-11.0, 1.0), (-8.0, 0.66), (-3.0, 0.62), (0.0, 0.68), (2.5, 0.72)], end=-13.45,
              roof=(1.45, 0.30, 1.10),
              horns=[((0.05, 0.95, 1.50), (0.15, 1.90, 4.15), 0.60, 0.13), ((0.10, -0.95, 1.45), (0.28, -1.90, 3.75), 0.56, 0.13)],
              wall=[(-14.0, 0.28), (-13.0, 0.40), (-11.0, 0.62), (-7.0, 0.85), (-2.0, 0.95), (10, 0.95)], horn_y=1.9),
    section_z=(5.2, 0.4, -4.0, -9.0),
)

MAN_PM1 = dict(
    info=_info('man_pm1', 28, 'Mandibular right first premolar', 'lower', crown_length=8.65, root_length=14.2, crown_md=7.0,
               cervix_md=4.9, crown_fl=7.6, cervix_fl=6.75, cej_mesial=1.0, cej_distal=0.0),
    seed=2800, H=8.65, R=14.2, lo=(-4.6, -4.9), hi=(4.6, 4.8),
    XM=[(-14.2, -0.20), (-13.5, 0.35), (-12.0, 0.72), (-11.0, 0.90), (-8.0, 1.30), (-5.0, 1.70), (-2.5, 2.05), (0.0, 2.42), (1.5, 2.80),
        (3.0, 3.28), (4.2, 3.47), (4.9, 3.50), (5.8, 3.40), (7.0, 3.15), (9.6, 2.95)],
    XD=[(-14.2, -1.20), (-13.5, -1.55), (-12.0, -1.78), (-11.0, -1.88), (-8.0, -2.10), (-5.0, -2.25), (-2.5, -2.35), (0.0, -2.45), (1.5, -2.85),
        (3.0, -3.25), (4.4, -3.46), (5.2, -3.50), (6.1, -3.41), (7.2, -3.18), (9.6, -2.95)],
    YF=[(-14.2, 0.55), (-13.5, 1.10), (-12.0, 1.55), (-11.0, 1.85), (-8.0, 2.50), (-5.0, 3.00), (-2.5, 3.22), (0.0, 3.32), (1.0, 3.60),
        (2.2, 3.74), (3.5, 3.60), (5.0, 3.10), (6.5, 2.38), (7.6, 1.78), (8.65, 1.25), (9.6, 0.85)],
    YL=[(-14.2, -0.55), (-13.5, -1.10), (-12.0, -1.55), (-11.0, -1.85), (-8.0, -2.55), (-5.0, -3.05), (-2.5, -3.30), (0.0, -3.42), (1.5, -3.60),
        (3.0, -3.78), (4.6, -3.86), (5.6, -3.80), (6.3, -3.58), (7.0, -3.25), (9.6, -2.60)],
    n_b=[(-14.2, 2.0), (-6, 2.05), (0, 2.15), (3, 2.3), (9.6, 2.3)], n_l=[(-14.2, 2.0), (-6, 2.0), (0, 2.05), (3, 2.1), (9.6, 2.1)],
    converge=0.17, half_bl=3.8, rim=0.50, shrink=(0.015, 0.014),
    cusps=dict(B=dict(tip=(0.20, 0.75), h=8.65, slope=0.95, ridge=(0.05, -1.0), ridge_slope=1.25, ridge_width=1.0, round=0.55, ridge_full=0.14, stretch=(1.1, 1.0)),
               L=dict(tip=(0.25, -2.80), h=6.15, slope=0.90, ridge=(0.0, 1.0), ridge_slope=0.50, round=0.5)),
    ridges=[dict(pts=[(0.20, 0.85, 8.55), (1.35, 1.00, 7.70), (2.45, 0.90, 6.80), (2.80, 0.0, 6.35), (2.70, -1.0, 5.90), (2.25, -2.0, 5.60),
                      (1.40, -2.95, 5.75), (0.25, -3.10, 6.05), (-1.00, -3.05, 5.90), (-2.10, -2.40, 5.90), (-2.75, -1.2, 6.20),
                      (-2.90, 0.0, 6.60), (-2.50, 0.90, 6.95), (-1.30, 1.00, 7.75)], slope=0.95, closed=True, smooth=90)],
    grooves=[([(1.45, -1.35), (0.70, -1.60), (0.0, -1.68), (-0.80, -1.60), (-1.55, -1.30)], 0.12, 0.20),
             ([(1.45, -1.35), (1.90, -2.30), (2.30, -3.10), (2.60, -3.90)], 0.26, 0.22)],          # mesiolingual groove
    supplemental=[([(1.45, -1.35), (1.95, -0.55), (2.15, 0.10)], 0.10), ([(-1.55, -1.30), (-2.05, -0.50), (-2.25, 0.15)], 0.10),
                  ([(1.45, -1.35), (1.10, -0.60), (1.05, 0.0)], 0.06), ([(-1.55, -1.30), (-1.20, -0.55), (-1.15, 0.05)], 0.06),
                  ([(-1.55, -1.30), (-1.80, -2.10), (-1.85, -2.70)], 0.08), ([(0.70, -1.60), (0.75, -0.80), (0.65, -0.20)], 0.05),
                  ([(-0.80, -1.60), (-0.85, -0.80), (-0.75, -0.20)], 0.05)],
    pits=[((1.45, -1.35), 0.30, 0.50), ((-1.55, -1.30), 0.34, 0.55)],
    apex=(-0.70, 0.0, 0.70, 1.3, 0.6), cej=(0.92, 0.28, 0.0), root_grooves=(0.08, 0.32, 2.0, 4.5, 9.5, 12.5, 0.26), root_converge=0.15,
    enamel=dict(wall_l=0.95, wall_b=1.10, tip=1.15, incline=1.28, z0=4.0, z1=5.7, span=6.0), perikymata=0.0015, scallop=0.006,
    pulp=dict(xc=[(-14.2, -0.70), (-11.0, -0.48), (-8.0, -0.25), (-4.0, -0.08), (0.0, 0.0), (5.0, 0.03)],
              yc=[(-14.2, 0.0), (0.0, -0.03), (2.0, 0.12), (3.2, 0.30), (5.0, 0.50)],
              rx=[(-13.65, 0.12), (-13.2, 0.14), (-12.2, 0.16), (-11.0, 0.19), (-9.2, 0.25), (-7.0, 0.32), (-5.0, 0.39), (-3.0, 0.47),
                  (-1.5, 0.55), (0.0, 0.64), (1.5, 0.70), (2.6, 0.64), (3.6, 0.52)],
              ry=[(-13.65, 0.15), (-13.2, 0.175), (-12.2, 0.20), (-11.0, 0.28), (-9.2, 0.40), (-7.0, 0.53), (-5.0, 0.65), (-3.0, 0.78),
                  (-1.5, 0.92), (0.0, 1.10), (1.5, 1.18), (2.6, 1.02), (3.6, 0.80)],
              waist=[(-14.2, 1.0), (0.0, 1.0)], end=-13.65,
              roof=(2.70, 0.30, 0.70, 0.60),
              horns=[((0.0, 0.35, 2.30), (0.05, 0.72, 4.75), 0.56, 0.12), ((0.10, -0.55, 2.20), (0.20, -1.20, 3.20), 0.42, 0.13)],
              wall=[(-14.2, 0.28), (-13.2, 0.40), (-11.2, 0.62), (-7.0, 0.85), (-2.0, 0.95), (10, 0.95)], horn_y=0.72),
    section_z=(5.6, 0.4, -4.0, -9.0),
)

MAN_PM2 = dict(
    info=_info('man_pm2', 29, 'Mandibular right second premolar', 'lower', crown_length=8.1, root_length=14.6, crown_md=7.05,
               cervix_md=5.0, crown_fl=8.1, cervix_fl=7.15, cej_mesial=1.0, cej_distal=0.0),
    seed=2900, H=8.1, R=14.6, lo=(-4.6, -5.1), hi=(4.6, 5.0),
    XM=[(-14.6, -0.10), (-13.9, 0.45), (-12.5, 0.85), (-11.0, 1.10), (-8.0, 1.50), (-5.0, 1.90), (-2.5, 2.20), (0.0, 2.50), (1.5, 2.90),
        (3.0, 3.28), (4.6, 3.50), (5.4, 3.54), (6.3, 3.46), (7.2, 3.28), (9.0, 3.10)],
    XD=[(-14.6, -1.30), (-13.9, -1.70), (-12.5, -1.95), (-11.0, -2.10), (-8.0, -2.30), (-5.0, -2.42), (-2.5, -2.47), (0.0, -2.50), (1.5, -2.90),
        (3.0, -3.26), (4.4, -3.48), (5.1, -3.52), (6.0, -3.44), (7.0, -3.26), (9.0, -3.10)],
    YF=[(-14.6, 0.60), (-13.9, 1.20), (-12.5, 1.70), (-11.0, 2.05), (-8.0, 2.70), (-5.0, 3.20), (-2.5, 3.45), (0.0, 3.55), (1.0, 3.85),
        (2.2, 4.00), (3.5, 3.90), (5.0, 3.50), (6.5, 2.95), (7.5, 2.50), (8.1, 2.25), (9.0, 1.90)],
    YL=[(-14.6, -0.60), (-13.9, -1.20), (-12.5, -1.70), (-11.0, -2.05), (-8.0, -2.70), (-5.0, -3.22), (-2.5, -3.50), (0.0, -3.60), (1.5, -3.85),
        (3.0, -4.02), (4.5, -4.10), (5.6, -4.02), (6.4, -3.78), (7.2, -3.40), (9.0, -2.70)],
    n_b=[(-14.6, 2.0), (-6, 2.1), (0, 2.25), (3, 2.45), (9.0, 2.45)], n_l=[(-14.6, 2.0), (-6, 2.1), (0, 2.3), (3, 2.6), (9.0, 2.6)],
    converge=0.04, half_bl=4.0, rim=0.50, shrink=(0.015, 0.016),
    cusps=dict(B=dict(tip=(0.25, 1.45), h=8.10, slope=0.95, ridge=(-0.1, -1.0), ridge_slope=1.05, ridge_width=0.9, stretch=(1.2, 1.0)),
               ML=dict(tip=(1.45, -2.45), h=7.00, slope=0.85, ridge=(-0.6, 1.0), ridge_slope=0.62),
               DL=dict(tip=(-1.55, -2.30), h=6.55, slope=0.85, ridge=(0.6, 1.0), ridge_slope=0.55)),
    ridges=[dict(pts=[(0.25, 1.60, 8.00), (1.55, 1.80, 7.40), (2.55, 1.60, 6.90), (2.90, 0.4, 6.70), (2.90, -0.8, 6.65), (2.60, -2.0, 6.70),
                      (1.45, -2.65, 6.95), (-0.10, -2.75, 6.25), (-1.55, -2.50, 6.50), (-2.55, -1.9, 6.30), (-2.90, -0.6, 6.35),
                      (-2.85, 0.6, 6.50), (-2.50, 1.60, 6.80), (-1.30, 1.85, 7.45)], slope=0.95, closed=True, smooth=90)],
    grooves=[([(-0.20, -0.70), (0.60, -0.55), (1.40, -0.35), (2.00, -0.30)], 0.24, 0.22),
             ([(-0.20, -0.70), (-1.00, -0.60), (-1.70, -0.45), (-2.10, -0.40)], 0.24, 0.22),
             ([(-0.20, -0.70), (-0.15, -1.60), (-0.10, -2.60), (-0.10, -3.40), (-0.10, -4.60)], 0.22, 0.22)],
    supplemental=[([(2.00, -0.30), (2.30, 0.50), (2.40, 1.10)], 0.10), ([(-2.10, -0.40), (-2.35, 0.45), (-2.45, 1.05)], 0.10),
                  ([(0.60, -0.55), (0.95, 0.25), (1.00, 0.85)], 0.07), ([(-1.00, -0.60), (-1.25, 0.20), (-1.25, 0.80)], 0.07),
                  ([(2.00, -0.30), (2.25, -1.00), (2.30, -1.50)], 0.07), ([(-2.10, -0.40), (-2.30, -1.05), (-2.30, -1.50)], 0.07),
                  ([(2.00, -0.30), (2.60, -0.35), (3.20, -0.40)], 0.05), ([(-0.15, -1.60), (0.45, -1.95), (0.80, -2.05)], 0.06),
                  ([(-0.15, -1.60), (-0.70, -1.85), (-1.00, -1.90)], 0.06)],
    pits=[((-0.20, -0.70), 0.20, 0.50), ((2.00, -0.30), 0.12, 0.40), ((-2.10, -0.40), 0.12, 0.40)],
    apex=(-0.75, 0.0, 0.78, 1.3, 0.5), cej=(0.94, 0.32, 0.0), root_grooves=(0.04, 0.34, 3.0, 5.0, 9.0, 11.0, 0.26),
    lingual_groove=(-0.10, 0.20, 5.0, 6.4),
    enamel=dict(wall_l=1.00, wall_b=1.14, tip=1.18, incline=1.34, z0=4.0, z1=5.7, span=6.0), perikymata=0.0015, scallop=0.006,
    pulp=dict(xc=[(-14.6, -0.72), (-11.0, -0.50), (-8.0, -0.28), (-4.0, -0.10), (0.0, 0.0), (5.0, 0.03)],
              yc=[(-14.6, 0.0), (0.0, -0.03), (2.0, 0.05), (3.2, 0.20), (5.0, 0.30)],
              rx=[(-14.05, 0.12), (-13.6, 0.14), (-12.6, 0.16), (-11.4, 0.19), (-9.6, 0.25), (-7.0, 0.33), (-5.0, 0.41), (-3.0, 0.50),
                  (-1.5, 0.59), (0.0, 0.69), (1.2, 0.75), (2.4, 0.70), (3.4, 0.56)],
              ry=[(-14.05, 0.15), (-13.6, 0.175), (-12.6, 0.20), (-11.4, 0.28), (-9.6, 0.40), (-7.0, 0.55), (-5.0, 0.68), (-3.0, 0.82),
                  (-1.5, 0.98), (0.0, 1.18), (1.2, 1.26), (2.4, 1.12), (3.4, 0.90)],
              waist=[(-14.6, 1.0), (0.0, 1.0)], end=-14.05,
              roof=(2.45, 0.30, 0.90),
              horns=[((0.05, 0.55, 2.00), (0.12, 1.25, 4.35), 0.58, 0.12), ((0.45, -0.80, 1.90), (1.05, -1.75, 3.35), 0.44, 0.13),
                     ((-0.45, -0.70, 1.80), (-1.05, -1.55, 2.85), 0.40, 0.13)],
              wall=[(-14.6, 0.28), (-13.6, 0.40), (-11.6, 0.62), (-7.0, 0.85), (-2.0, 0.95), (10, 0.95)], horn_y=1.25),
    section_z=(5.4, 0.4, -4.0, -9.0),
)


def _enamel(g, S, hc, uy, tips, ux=None):
    e = S['enamel']
    T_wall = e['wall_l'] + (e['wall_b'] - e['wall_l']) * smoothstep(uy, -0.5, 0.5)
    if ux is not None and e.get('prox'):
        pm_, pd_ = e['prox']                                              # proximal enamel at the contacts: (mesial, distal)
        T_wall = T_wall * (1.0 - pm_ * np.maximum(ux, 0.0) ** 3 - pd_ * np.maximum(-ux, 0.0) ** 3)
    r = [np.sqrt((g.x - t[0]) ** 2 + (g.y - t[1]) ** 2) for t in tips]
    r_tip = np.minimum.reduce(r)
    tip = np.broadcast_to(np.asarray(e['tip'], float), (len(tips),))       # one value, or one per cusp (the palatal cusp thicker)
    T_tip = np.choose(np.argmin(np.stack(r), axis=0), tip) if np.ptp(tip) else tip[0]
    T_occ = T_tip + (e['incline'] - T_tip) * smoothstep(r_tip, 0.5, 1.8)
    T = T_wall + (T_occ - T_wall) * smoothstep(g.z, e['z0'], e['z1'])
    return K.enamel_map(hc, T, e['span'])


def _pulp_single(g, h, P, seed):
    """One continuous pulp, as in a single-canal premolar, which has no chamber floor: an oval space, widest
    buccolingually in the cervical third, that narrows smoothly into the canal and tapers to its end. Its roof
    sags between broad-based horns, one towards each cusp tip."""
    zs = g.zs
    xc = curve(P['xc'])(zs) + 0.03 * noise1d(zs, 4.0, seed + 20)
    yc = curve(P['yc'])(zs) + 0.03 * noise1d(zs, 4.0, seed + 21)
    rx, ry = curve(P['rx'], smooth=0.45), curve(P['ry'], smooth=0.45)
    body = K.ribbon(g, h, xc, yc, rx(zs), ry(zs), curve(P['waist'], smooth=0.6)(zs))
    roof, share, reach, drop = (tuple(P['roof']) + (0.40,))[:4]
    rise = np.zeros(np.broadcast(g.x, g.y).shape, F32)                      # the roof rises towards each horn
    for a, b, *_ in P['horns']:
        rise = np.maximum(rise, share * (b[2] - roof) * np.exp(-((g.x - a[0]) ** 2 + (g.y - a[1]) ** 2) / reach ** 2))
    k = np.searchsorted(zs, roof)                                           # and curves down to the walls
    rn = np.sqrt(((g.x - xc[k]) / rx(roof)) ** 2 + ((g.y - yc[k]) / ry(roof)) ** 2)
    rise = rise - drop * smoothstep(rn, 0.45, 1.05)
    body = smax(smax(body, g.z - (roof + rise), 0.50), -(g.z - P['end']), 0.15)
    for hn in P['horns']:
        body = smin(body, K.horn(g, *hn, flare=2.0), 0.40)
    wall = curve(P['wall'])(zs)
    hy = P['horn_y']; (a0, b0) = P['horns'][0][:2]
    path = dict(fl=lambda q: np.interp(q, zs, xc),
                md=lambda X, Z: (np.interp(Z, zs, yc) + (a0[1] - np.interp(Z, zs, yc)) * smoothstep(Z, a0[2] - 1.6, a0[2])
                                 + (b0[1] - a0[1]) * np.clip((Z - a0[2]) / (b0[2] - a0[2]), 0.0, 1.0)))
    return body.astype(F32), wall, path


def _single(h, S):
    H, R, seed = S['H'], S['R'], S['seed']
    g = Grid((S['lo'][0], S['lo'][1], -R - 0.9), (S['hi'][0], S['hi'][1], H + 0.9), h)
    x, y, z, zs = g.x, g.y, g.z, g.zs
    xm, xd, yf, yl = [curve(S[k], smooth=0.30)(zs) for k in ('XM', 'XD', 'YF', 'YL')]
    crown = smoothstep(z, 0.0, 3.0)
    kx, ky = S.get('shrink', (0.0, 0.0))                                    # fine adjustment of the crown's two diameters
    xw = x * (1.0 + kx * crown) * (1.0 + S['converge'] * crown * (-y / S['half_bl']))            # the crown converges lingually
    if S.get('root_converge'):                                              # and so does the root
        xw = xw * (1.0 + S['root_converge'] * smoothstep(-z, 0.5, 2.5) * (-y / S['half_bl']))
    nb, nl = curve(S['n_b'])(zs), curve(S['n_l'])(zs)
    body = Loft(xm, xd, yf, yl, n=(nb, nb, nl, nl))
    d = to_distance(body.evaluate(xw, y * (1.0 + ky * crown)), h)
    ux, uy = body.directions()
    buccal = smoothstep(uy, 0.35, 0.80); lingual = smoothstep(-uy, 0.35, 0.80)
    # root: shallow longitudinal depressions on the mesial and distal surfaces
    gm, gd, a0, a1, b0, b1, gw = S['root_grooves']
    groove = smoothstep(-z, a0, a1) * (1.0 - smoothstep(-z, b0, b1))
    d = d + groove * bump(uy, 0.0, gw) * (gm * smoothstep(ux, 0.6, 0.9) + gd * smoothstep(-ux, 0.6, 0.9))
    # buccal surface: the buccal ridge between two faint depressions
    d = d + 0.05 * smoothstep(z, 2.5, 5.0) * buccal * (bump(x, 1.65, 0.6) + bump(x, -1.65, 0.6))
    d_c = d
    if 'lingual_groove' in S:                                                   # groove between two lingual cusps
        lx, depth, z0, z1 = S['lingual_groove']
        d_c = d + lingual * depth * smoothstep(z, z0, z1) * bump(x, lx, 0.45)
    Zs, Zc = K.occlusal_table(g, seed, S['cusps'], S['ridges'], S['grooves'], S['supplemental'], S['pits'])
    ax, ay, ar, asl, aky = S['apex']
    apex = dome(x, y, z, ax, ay, -R, ar, asl, top=False, ky=aky)
    outer_s = smax(smax(d, K.top_field(g, Zs), S['rim']), apex, 0.25)
    outer = smax(smax(d_c, K.top_field(g, Zc), S['rim']), apex, 0.25)
    cm, cd, cl = S['cej']
    cej = cm * np.maximum(ux, 0) ** 2.5 + cd * np.maximum(-ux, 0) ** 2.5 + cl * smoothstep(-uy, -0.85, 0.85)
    hc = z - cej
    outer, outer_s = K.finish_surface(g, (outer, outer_s), hc, seed, S['perikymata'])
    tips = [c['tip'] for c in S['cusps'].values()]
    t = _enamel(g, S, hc, uy, tips, ux)
    del ux, uy, buccal, lingual, cej, d, d_c
    pulp, wall, path = _pulp_single(g, h, S['pulp'], seed)
    fields = tissues(g, outer, outer_s, t, pulp, wall, seed=seed, scallop=S['scallop'])
    lm = dict(cusps={k: c['tip'] for k, c in S['cusps'].items()}, pits=[p[0] for p in S['pits']], roots=1)
    return dict(grid=g, fields=fields, info=S['info'], section_path=path, section_z=S['section_z'], landmarks=lm)


# ------------------------------------------------------------------------------------------------
# Maxillary first premolar: two cusps, a mesial developmental depression, and a root trunk that
# divides into a buccal and a palatal root.

PM1_INFO = _info('max_pm1', 5, 'Maxillary right first premolar', 'upper', crown_length=8.55, root_length=13.6, crown_md=7.05,
                 cervix_md=4.9, crown_fl=9.1, cervix_fl=8.1, cej_mesial=1.0, cej_distal=0.0)
PM1_CUSPS = dict(B=dict(tip=(-0.45, 2.75), h=8.55, slope=0.95, ridge=(0.1, -1.0), ridge_slope=0.86, stretch=(1.2, 1.0), ridge_full=0.18, round=0.5),
                 L=dict(tip=(0.45, -2.85), h=7.55, slope=0.85, ridge=(-0.05, 1.0), ridge_slope=0.60, stretch=(1.2, 1.0), ridge_full=0.18))
PM1_PITS = [((1.75, -0.20), 0.16, 0.45), ((-1.70, -0.20), 0.15, 0.45)]


def _max_pm1(h):
    seed = 500
    ZF = -6.3                                 # level of the bifurcation below the buccal cervical line (middle third of the root)
    g = Grid((-4.6, -5.6, -14.6), (4.6, 5.5, 9.5), h)
    x, y, z, zs = g.x, g.y, g.z, g.zs
    XM = curve([(-5.0, 2.12), (-3.0, 2.28), (-1.5, 2.45), (0.0, 2.60), (1.5, 2.95), (3.0, 3.32), (4.2, 3.50), (5.0, 3.53),
                (6.0, 3.44), (7.2, 3.22), (9.6, 3.00)], smooth=0.30)(zs)
    XD = curve([(-5.0, -2.10), (-3.0, -2.25), (-1.5, -2.38), (0.0, -2.50), (1.5, -2.90), (3.0, -3.32), (4.0, -3.49), (4.7, -3.52),
                (5.7, -3.44), (7.0, -3.22), (9.6, -3.00)], smooth=0.30)(zs)
    YB = curve([(-5.0, 3.75), (-2.5, 3.90), (0.0, 4.02), (1.0, 4.32), (2.4, 4.50), (3.6, 4.42), (5.0, 4.10), (6.5, 3.65),
                (7.6, 3.30), (8.55, 3.05), (9.6, 2.80)], smooth=0.30)(zs)
    YL = curve([(-5.0, -3.80), (-2.5, -3.95), (0.0, -4.08), (1.5, -4.40), (3.0, -4.58), (4.3, -4.62), (5.6, -4.40), (6.6, -4.00),
                (7.5, -3.55), (9.6, -2.90)], smooth=0.30)(zs)
    crown = smoothstep(z, 0.0, 3.0)
    xw = x * (1.0 + 0.017 * crown) * (1.0 + 0.10 * crown * (-y / 4.5))      # narrower mesiodistally at the lingual
    nb = curve([(-5, 2.2), (0, 2.3), (3, 2.45), (9.6, 2.45)])(zs); nl = curve([(-5, 2.2), (0, 2.2), (3, 2.25), (9.6, 2.25)])(zs)
    walls = Loft(XM, XD, YB, YL, n=(nb, nb, nl, nl))
    dW = to_distance(walls.evaluate(xw, y * (1.0 + 0.017 * crown)), h)
    ux, uy = walls.directions()
    buccal = smoothstep(uy, 0.35, 0.80)
    dW = dW + 0.05 * smoothstep(z, 2.5, 5.0) * buccal * (bump(x, 1.65, 0.6) + bump(x, -1.65, 0.6))

    ridges = [dict(pts=[(-0.45, 2.85, 8.45), (1.20, 2.80, 7.40), (2.50, 2.30, 6.55), (2.90, 1.0, 6.60), (2.90, -0.4, 6.65), (2.80, -1.6, 6.70),
                        (2.20, -2.55, 6.85), (1.40, -2.95, 7.20), (0.45, -3.00, 7.45), (-0.70, -2.95, 7.15), (-2.10, -2.50, 6.70),
                        (-2.70, -1.6, 6.50), (-2.85, -0.3, 6.45), (-2.85, 1.0, 6.45), (-2.50, 2.25, 6.50), (-1.50, 2.80, 7.35)],
                   slope=0.95, closed=True, smooth=90)]
    grooves = [([(1.75, -0.20), (0.90, -0.12), (0.0, -0.20), (-0.90, -0.15), (-1.70, -0.20)], 0.27, 0.22),
               ([(1.75, -0.20), (2.50, -0.40), (3.20, -0.60), (3.90, -0.80)], 0.14, 0.20)]     # mesial marginal groove
    supplemental = [([(1.75, -0.20), (2.15, 0.60), (2.30, 1.30)], 0.10), ([(1.75, -0.20), (2.10, -1.00), (2.15, -1.70)], 0.09),
                    ([(-1.70, -0.20), (-2.10, 0.60), (-2.25, 1.30)], 0.10), ([(-1.70, -0.20), (-2.05, -1.00), (-2.10, -1.70)], 0.09),
                    ([(-1.70, -0.20), (-2.40, -0.25), (-3.00, -0.30)], 0.05), ([(0.90, -0.12), (1.05, 0.80), (0.95, 1.50)], 0.07),
                    ([(-0.90, -0.15), (-1.10, 0.75), (-1.00, 1.45)], 0.07), ([(0.90, -0.12), (1.00, -0.95), (0.90, -1.60)], 0.06),
                    ([(-0.90, -0.15), (-1.05, -0.95), (-0.95, -1.55)], 0.06)]
    Zs, Zc = K.occlusal_table(g, seed, PM1_CUSPS, ridges, grooves, supplemental, PM1_PITS)

    # --- roots. Faces are listed crown to apex; the inner faces part at the bifurcation.
    c = lambda pts, s=0.30: curve(sorted(pts), smooth=s)(zs)
    inner = [(0.0, 0.70), (ZF + 2.0, 0.45), (ZF + 0.5, 0.15), (ZF, 0.0), (ZF - 0.6, -0.22), (ZF - 1.5, -0.55), (ZF - 3.0, -0.95),
             (ZF - 5.0, -1.30), (-13.2, -1.45), (-14.6, -1.50)]
    rb = Loft(c([(0.0, 2.45), (-2.0, 2.24), (-4.0, 1.96), (-6.0, 1.74), (-8.0, 1.54), (-10.0, 1.35), (-12.0, 0.90), (-13.2, 0.45), (-14.6, 0.30)]),
              c([(0.0, -2.45), (-2.0, -2.29), (-4.0, -2.06), (-6.0, -1.90), (-8.0, -1.81), (-10.0, -1.80), (-12.0, -1.55), (-13.2, -1.30), (-14.6, -1.20)]),
              c([(0.0, 4.05), (-2.0, 3.92), (-4.0, 3.80), (-6.0, 3.72), (-8.0, 3.72), (-10.0, 3.60), (-12.0, 3.15), (-13.2, 2.80), (-14.6, 2.70)]),
              c([(zz, -v) for zz, v in inner], 0.2), n=(2.5, 2.5, 2.3, 2.3))
    dB = to_distance(rb.evaluate(x, y), h)
    bx, by = rb.directions()
    dB = dB + (0.42 - 0.22 * smoothstep(-z, 8.5, 11.5)) * smoothstep(-z, -ZF + 0.5, -ZF + 1.6) * (1.0 - smoothstep(-z, 11.5, 13.0)) * bump(bx, 0.0, 0.45) * smoothstep(-by, 0.3, 0.9)   # furcation groove on the palatal face of the buccal root
    dB = smax(dB, dome(x, y, z, -0.45, 2.15, -13.6, 0.55, 1.6, top=False), 0.25)
    rp = Loft(c([(0.0, 2.40), (-2.0, 2.18), (-4.0, 1.88), (-6.0, 1.64), (-8.0, 1.44), (-10.0, 1.22), (-11.6, 0.85), (-12.5, 0.50), (-14.6, 0.35)]),
              c([(0.0, -2.42), (-2.0, -2.24), (-4.0, -1.98), (-6.0, -1.80), (-8.0, -1.66), (-10.0, -1.58), (-11.6, -1.32), (-12.5, -1.12), (-14.6, -1.05)]),
              c(inner, 0.2),
              c([(0.0, -4.10), (-2.0, -3.96), (-4.0, -3.84), (-6.0, -3.76), (-8.0, -3.76), (-10.0, -3.55), (-11.6, -3.10), (-12.5, -2.72), (-14.6, -2.60)]),
              n=(2.3, 2.3, 2.5, 2.5))
    dP = smax(to_distance(rp.evaluate(x, y), h), dome(x, y, z, -0.36, -2.10, -12.8, 0.55, 1.6, top=False), 0.25)
    roots = smin(dB, dP, 0.55)
    w = smoothstep(-z, 0.6, 3.6)
    body = (1.0 - w) * dW + w * roots
    # mesial developmental depression: from just cervical to the mesial contact across the cervical line and down
    # the root trunk to the bifurcation, where the groove between the two roots takes over; the distal trunk
    # depression is partly filled, so it stays shallower than the mesial
    mid_md = bump(uy, -0.05, 0.26)
    body = body + mid_md * smoothstep(ux, 0.55, 0.90) * curve([(-6.4, 0.0), (-5.0, 0.12), (-3.0, 0.38), (-1.5, 0.60), (0.5, 0.70), (2.0, 0.55),
                                                               (3.4, 0.22), (4.6, 0.0)], smooth=0.4)(zs)
    body = body - 0.20 * bump(uy, 0.0, 0.30) * smoothstep(-ux, 0.55, 0.90) * smoothstep(-z, 1.5, 3.0) * (1.0 - smoothstep(-z, 5.5, 6.6))
    outer_s = smax(body, K.top_field(g, Zs), 0.50)
    outer = smax(body, K.top_field(g, Zc), 0.50)
    del dB, dP, roots, dW, body, w, bx, by

    cej = 1.08 * np.maximum(ux, 0) ** 2.5 + 0.40 * np.maximum(-ux, 0) ** 2.5
    hc = z - cej
    outer, outer_s = K.finish_surface(g, (outer, outer_s), hc, seed, 0.0015)
    S = dict(enamel=dict(wall_l=1.14, wall_b=1.00, tip=(1.00, 1.36), incline=1.34, z0=4.3, z1=6.0, span=6.0, prox=(0.0, -0.12)))   # distal contact enamel a little thicker than mesial
    t = _enamel(g, S, hc, uy, [c_['tip'] for c_ in PM1_CUSPS.values()], ux)
    del ux, uy, buccal, cej

    # --- pulp. Chamber: broad buccolingually and narrow mesiodistally, a reduced copy of the crown whose walls
    # converge to a floor drawn through the buccal and palatal orifices. The roof sags between two broad-based
    # horns, the buccal higher; the floor is convex, highest between the orifices, and the two canals funnel out
    # of its buccal and palatal angles and taper to their apices.
    ch = K.chamber(g, h, dict(
        centre=(0.0, -0.02), half_md=(0.66, 0.66), half_bl=(2.05, 1.95), md_by_y=0.02, n=2.4, roof=0.55, floor=-1.42,
        floor_drop=0.40, floor_outline=[(0.06, 1.15), (0.06, -1.17), (-0.06, -1.17), (-0.06, 1.15)], floor_margin=0.32,
        orifices=[(0.0, 1.15), (0.0, -1.17)], orifice_dip=0.30, floor_grooves=[((0.0, 1.15), (0.0, -1.17), 0.06, 0.30)],
        roof_rise=0.32, roof_reach=1.20), [
        ((-0.10, 1.10, 0.95), (-0.20, 2.05, 4.35), 0.62, 0.13, 2.0),   # buccal
        ((0.08, -1.10, 0.95), (0.33, -2.10, 3.45), 0.60, 0.13, 2.0)])  # palatal
    xcb = curve([(-13.1, -0.42), (-10.0, -0.22), (-7.0, -0.10), (-3.0, 0.0), (0.0, 0.0)])
    ycb = curve([(-13.1, 2.12), (-10.0, 2.25), (-8.5, 2.12), (-7.0, 1.90), (-5.0, 1.58), (-3.0, 1.30), (-1.5, 1.18), (0.0, 1.15)])
    rbl = curve([(-13.1, 0.13), (-12.1, 0.15), (-10.0, 0.21), (-7.0, 0.27), (-4.5, 0.33), (-2.8, 0.42), (-1.6, 0.52), (0.0, 0.55)], smooth=0.25)
    rmd = lambda q: 0.9 * rbl(q)
    cb = K.canal(g, xcb, ycb, rmd, rbl, -1.0, -13.05)
    xcp = curve([(-12.4, -0.34), (-10.0, -0.20), (-7.0, -0.08), (-3.0, 0.0), (0.0, 0.0)])
    ycp = curve([(-12.4, -2.08), (-10.0, -2.27), (-8.5, -2.14), (-7.0, -1.92), (-5.0, -1.60), (-3.0, -1.30), (-1.5, -1.18), (0.0, -1.15)])
    rpl = curve([(-12.4, 0.14), (-11.4, 0.16), (-10.0, 0.21), (-7.0, 0.28), (-4.5, 0.34), (-2.8, 0.43), (-1.6, 0.53), (0.0, 0.56)], smooth=0.25)
    cp = K.canal(g, xcp, ycp, lambda q: 0.9 * rpl(q), rpl, -1.0, -12.3)
    pulp = smin(ch, np.minimum(cb, cp), 0.50)
    wall = curve([(-14.6, 0.28), (-13.0, 0.40), (-11.0, 0.60), (-7.0, 0.80), (-2.0, 0.95), (10, 0.95)])(zs)
    fields = tissues(g, outer, outer_s, t, pulp, wall, seed=seed, scallop=0.006)

    def fl_path(Y, Z):                        # through the buccal canal on the buccal side and the palatal canal on the other
        return np.where(Y > 0, xcb(Z), xcp(Z)) * smoothstep(-Z, 1.0, 4.0)
    def md_path(X, Z):                        # through the buccal horn and the buccal canal
        low = smoothstep(-Z, 1.0, 3.0)
        return low * ycb(Z) + (1.0 - low) * (1.15 + 0.95 * np.clip((Z - 0.8) / 3.55, 0.0, 1.0)) - 0.0 * X
    box_b, box_p = (-3.0, 3.0, 0.3, 5.0), (-3.0, 3.0, -5.0, -0.3)
    lm = dict(cusps={k: c_['tip'] for k, c_ in PM1_CUSPS.items()}, pits=[p[0] for p in PM1_PITS], chamber=(0.0, 0.0),
              furcation=(0.0, 0.0), trunk=dict(mesial=(1.1, 0.0), distal=(-1.2, 0.0)),
              roots=dict(buccal=box_b, palatal=box_p), canals=dict(buccal=box_b, palatal=box_p))
    return dict(grid=g, fields=fields, info=PM1_INFO, section_path=dict(fl=fl_path, md=md_path),
                section_z=(5.2, 0.4, -4.0, -9.0), landmarks=lm)


VARIANTS = {'max_pm1': _max_pm1, 'max_pm2': lambda h: _single(h, MAX_PM2), 'man_pm1': lambda h: _single(h, MAN_PM1),
            'man_pm2': lambda h: _single(h, MAN_PM2)}


def build(h=0.1, variant='max_pm1'):
    return VARIANTS[variant](h)
