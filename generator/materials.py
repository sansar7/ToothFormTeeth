"""Recorded texture and material properties of the tooth tissues, attached to every designed tooth.

The mesh carries relief down to about 0.2 mm. Finer structure (true perikymata spacing, enamel
micro-roughness, junction scallops, tubules) is recorded here for a renderer to apply as shading.
Values were collected on 2026-11-17. 'measured' values were read in the cited source or its abstract;
'assumed' values have no measurement behind them and say so."""

MATERIALS = {
    'enamel': {
        'optical': {
            'refractive_index': {'value': 1.631, 'sd': 0.007, 'source': 'Meng 2009, doi:10.1117/1.3130322 (OCT, in vitro)'},
            'scattering_per_cm': {'543nm': 105, '632nm': 60, '1053nm': 15, 'source': 'Fried 1995, doi:10.1364/AO.34.001278'},
            'absorption_per_cm': {'value': '<1', 'source': 'Fried 1995'},
            'anisotropy_g': {'value': 0.96, 'note': 'Henyey-Greenstein lobe plus a 30-60% isotropic part', 'source': 'Fried 1995'},
            'translucency_parameter_1mm': {'value': 18.7, 'source': 'Yu 2009, Acta Odontol Scand 67:57 (as cited)'},
            'opalescence_parameter': {'value': 22.9, 'sd': 1.9, 'source': 'Lee and Yu 2007, doi:10.1016/j.jdent.2007.05.010'},
            'cielab_1mm_slab_over_black': {'L': 65.61, 'a': -2.35, 'b': 6.46, 'source': 'doi:10.1186/s12903-021-01404-7'},
        },
        'surface': {
            'roughness_sa_um': {'value': 1.4, 'note': 'natural unpolished enamel, median 1.32-1.45; polished 0.04-0.05', 'source': 'Mullan 2017, doi:10.1016/j.dental.2017.04.004 (secondary report of the medians)'},
            'gloss_units': {'value': '80-110', 'source': 'Lefever 2012, Am J Dent 25:54; Oper Dent 2020;45:134'},
            'perikymata_groove_depth_um': {'upper_central_incisor': 1.79, 'upper_canine': 4.18, 'range': '1.1-11.3', 'source': 'doi:10.1038/s41598-020-80148-w (confocal profilometry)'},
            'perikymata_spacing_um': {'mid_crown': '50-100', 'near_cervix': '30-40', 'count_per_anterior_crown': 136, 'source': 'doi:10.1364/BOE.4.002124; Dean and Reid 2001, doi:10.1002/ajpa.1116'},
        },
        'structure': {'rod_diameter_um': 5, 'aprismatic_surface_layer_um': 30, 'source': 'doi:10.1038/ijos.2014.21; doi:10.1016/j.archoralbio.2017.11.008'},
        'physical': {'mineral_fraction': 0.96, 'hardness_gpa': '3.1-4.1', 'elastic_modulus_gpa': '75-87', 'source': 'doi:10.1038/ijos.2014.21'},
    },
    'dentin': {
        'optical': {
            'refractive_index': {'value': 1.540, 'sd': 0.013, 'source': 'Meng 2009'},
            'scattering_per_cm': {'value': 260, 'note': 'little change from 500 to 1050 nm', 'source': 'Fried 1995'},
            'absorption_per_cm': {'value': 4, 'source': 'Fried 1995'},
            'anisotropy_g': {'value': 0.93, 'note': 'plus about 2% isotropic; light is guided along the tubules (intensity ratio across/along 2.88)', 'source': 'Fried 1995; doi:10.1159/000262033'},
            'translucency_parameter_1mm': {'value': 16.4, 'source': 'Yu 2009 (as cited)'},
            'cielab_1mm_slab_over_black': {'L': 86.89, 'a': -1.22, 'b': 7.57, 'source': 'doi:10.1186/s12903-021-01404-7'},
        },
        'junction': {'scallop_equivalent_diameter_um': {'molar': 41, 'incisor': 32, 'canine': 28, 'note': 'from scallop areas 1311, 788 and 616 um2', 'source': 'doi:10.1016/j.jdent.2010.03.010'}},
        'structure': {'tubules_per_mm2': {'near_pulp': 45000, 'middle': 29500, 'near_enamel': 20000}, 'tubule_diameter_um': {'near_pulp': 2.5, 'middle': 1.2, 'near_enamel': 0.9},
                      'source': 'Garberoglio and Brannstrom 1976, doi:10.1016/s0003-9969(76)80003-9 (as cited)'},
        'physical': {'mineral_fraction': '0.65-0.70', 'intertubular_modulus_gpa': '17-25', 'source': 'doi:10.1038/ijos.2014.21'},
    },
    'cementum': {
        'optical': {'refractive_index': {'value': 1.582, 'sd': 0.010, 'source': 'Meng 2009'}},
        'surface': {'roughness_rq_um': {'value': 1.58, 'sd': 0.55, 'note': 'untreated root surface', 'source': 'doi:10.3390/jcm14176174'}},
        'thickness_um': {'cervical': 97, 'middle': 158, 'apical': 217, 'note': 'medians; not a separate layer in the mesh', 'source': 'Birimisa 2021, J Forensic Odontostomatol 39(3):41'},
        'junction_with_enamel': {'edge_to_edge': 0.525, 'gap': 0.40, 'cementum_over_enamel': 0.075, 'source': 'doi:10.4103/0975-1475.132531'},
        'physical': {'mineral_fraction': '0.45-0.50', 'source': 'doi:10.1038/ijos.2014.21'},
    },
    'pulp': {
        'optical': {'note': 'No measured optical properties of pulp were found. Assumed: loose connective tissue with 0.5-5% blood by volume, refractive index about 1.39, anisotropy 0.8-0.9 (as used in a published light-transport model).',
                    'refractive_index_assumed': 1.39, 'anisotropy_g_assumed': '0.8-0.9', 'source': 'doi:10.3390/s25103217'},
        'physical': {'water_fraction': '0.75-0.80'},
    },
    'whole_tooth': {
        'cielab_extracted_incisors': {'L': 69.9, 'a': 1.22, 'b': 17.9, 'source': 'ten Bosch and Coops 1995, doi:10.1177/00220345950740011401'},
        'cielab_by_region': {'gingival': [72.6, 1.5, 18.4], 'middle': [72.4, 1.2, 16.2], 'incisal': [71.4, 0.9, 12.8], 'source': "O'Brien 1997, doi:10.1016/S0109-5641(97)80121-2"},
        'note': 'Tooth colour follows the dentin; enamel scattering sets lightness.',
    },
}

# What the 0.05 mm mesh itself carries, per tooth (millimetres): the depth of the perikymata grooves
# (twice the designed amplitude) and the relief of the junction's scalloping.
MODELLED = {
    'max_central': {'perikymata_groove_depth': 0.0018, 'junction_scallop_relief': 0.012},
    'max_lateral': {'perikymata_groove_depth': 0.0020, 'junction_scallop_relief': 0.012},
    'max_canine': {'perikymata_groove_depth': 0.0042, 'junction_scallop_relief': 0.010},
    'man_central': {'perikymata_groove_depth': 0.0020, 'junction_scallop_relief': 0.010},
    'man_lateral': {'perikymata_groove_depth': 0.0020, 'junction_scallop_relief': 0.010},
    'man_canine': {'perikymata_groove_depth': 0.0036, 'junction_scallop_relief': 0.010},
    'max_pm1': {'perikymata_groove_depth': 0.0030, 'junction_scallop_relief': 0.012},
    'max_pm2': {'perikymata_groove_depth': 0.0030, 'junction_scallop_relief': 0.012},
    'man_pm1': {'perikymata_groove_depth': 0.0030, 'junction_scallop_relief': 0.012},
    'man_pm2': {'perikymata_groove_depth': 0.0030, 'junction_scallop_relief': 0.012},
    'max_m1': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'max_m2': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'max_m3': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'man_m1': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'man_m2': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'man_m3': {'perikymata_groove_depth': 0.0024, 'junction_scallop_relief': 0.014},
    'all': {'perikymata_spacing': 0.20, 'junction_scallop_size': 0.36, 'root_roughness_relief': '0.006-0.018 over 0.3-1.3 mm',
            'note': 'Depths follow the measurements; spacings are 2-10 times coarser than the real structures so that the mesh can hold them.'},
}
