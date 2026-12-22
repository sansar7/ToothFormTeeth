"""Recorded dimensions the designed teeth are compared with. Each entry: measurement key, recorded value,
its spread or range as published, source key (see SOURCES) and a note on what was measured.
Values were collected on 2026-11-17 and 2026-11-18, and on 2026-12-21 for the third generation. For publication the sources are cited as published, with a
DOI or PubMed link where there is one; HOW says how each source was read and KIND what it is. Values whose only
source was unpublished course or lecture notes were dropped, and a value from a textbook is kept only where it
is set against a design. Sources marked 'not read' are quoted from another publication."""

SOURCES = {    # key: (citation as published, link or '')
    'Wheeler': ("Nelson SJ, Ash MM Jr. Wheeler's Dental Anatomy, Physiology and Occlusion. 9th ed. St. Louis: Saunders Elsevier; 2010. Measurement tables and aspect descriptions of the maxillary central incisor (chapter 6), the maxillary canine (chapter 8) and the mandibular first molar (chapter 12).", ''),
    'Woelfel': ("Scheid RC, Weiss G. Woelfel's Dental Anatomy. Enhanced ed. Burlington (MA): Jones & Bartlett Learning (ISBN 9781284222913; year not recorded). Tables 2-5A, 3-4 and 5-8: measured averages of extracted teeth (398 maxillary central incisors, 321 maxillary canines, 281 mandibular first molars).", ''),
    'Magne2003': ('Magne P, Gallucci GO, Belser UC. Anatomic crown width/length ratios of unworn and worn maxillary teeth in white subjects. J Prosthet Dent. 2003;89(5):453-461.', 'https://doi.org/10.1016/S0022-3913(03)00125-2'),
    'BaHattab2025': ('Ba-Hattab R, Tamr A, Shaweesh M, Alabduljabbar SJ, Alhaija ESA. Three-dimensional evaluation of pulp chamber volume and dimensions across skeletal and dental malocclusions using CBCT: a retrospective cross-sectional study. Clin Oral Investig. 2025;29(11):516.', 'https://doi.org/10.1007/s00784-025-06568-y'),
    'AlZahawi2023': ('Al-Zahawi AR, Ibrahim RO, Talabani RM, Dawood SN, Garib DSH, Abdalla AO. Age and sex related change in tooth enamel thickness of maxillary incisors measured by cone beam computed tomography. BMC Oral Health. 2023;23(1):971.', 'https://doi.org/10.1186/s12903-023-03639-y'),
    'Janosi2024': ('Jánosi KM, Cerghizan D, Mureșan IÉ, Kovács A, Szász A, Markovics ER, et al. Quantitative evaluation of enamel thickness in maxillary central incisors in different age groups utilizing cone beam computed tomography a retrospective analysis. Diagnostics (Basel). 2024;14(22):2518.', 'https://doi.org/10.3390/diagnostics14222518'),
    'Atsu2005': ('Atsu SS, Aka PS, Kucukesmen HC, Kilicarslan MA, Atakan C. Age-related changes in tooth enamel as measured by electron microscopy: implications for porcelain laminate veneers. J Prosthet Dent. 2005;94(4):336-341.', 'https://doi.org/10.1016/j.prosdent.2005.08.008'),
    'Sturdevant': ("Sturdevant's Art and Science of Operative Dentistry (edition, authors and year not recorded). Chapter 1, Clinical Significance of Dental Anatomy, Histology, Physiology, and Occlusion (enamel thickness at incisal ridges and cusps).", ''),
    'ProximalReview': ('Kailasam V, Rangarajan H, Easwaran HN, Muthu MS. Proximal enamel thickness of the permanent teeth: a systematic review and meta-analysis. Am J Orthod Dentofacial Orthop. 2021;160(6):793-804.e3.', 'https://doi.org/10.1016/j.ajodo.2021.05.007'),
    'Kohok2025': ('Kohok MA, Mandwe A, Bhardwaj A, Wahjuningrum DA, Arora S, Diah D, et al. CBCT based three dimensional odontometric mapping of maxillary anterior teeth in an Indian cohort to guide precision endodontic access cavity preparation. Sci Rep. 2025;15(1):38678.', 'https://doi.org/10.1038/s41598-025-21978-4'),
    'Wu2000': ("Wu MK, R'oris A, Barkis D, Wesselink PR. Prevalence and extent of long oval canals in the apical third. Oral Surg Oral Med Oral Pathol Oral Radiol Endod. 2000;89(6):739-743.", 'https://doi.org/10.1067/moe.2000.106344'),
    'BOR2022': ('Mazzi-Chaves JF, Leoni GB, Oliveira JS, Silva-Sousa YTC, Silva RG, Pauwels R, et al. Influence of anatomical features in the endodontic treatment planning of maxillary anterior teeth. Braz Oral Res. 2022;36:e005.', 'https://doi.org/10.1590/1807-3107bor-2022.vol36.0005'),
    'Sojcic2023': ('Bučević Sojčić P, Leder Horina J, Jurčević Lulić T, Bočkaj N, Jurić H. Measurement of the dentin wall thickness of the maxillary central incisor in relation to the stage of root development: a pilot study. Acta Stomatol Croat. 2023;57(3):206-215.', 'https://doi.org/10.15644/asc57/3/1'),
    'Suteerapongpun2017': ('Suteerapongpun P, Sirabanchongkran S, Wattanachai T, Sriwilas P, Jotikasthira D. Root surface areas of maxillary permanent teeth in anterior normal overbite and anterior open bite assessed using cone-beam computed tomography. Imaging Sci Dent. 2017;47(4):241-246.', 'https://doi.org/10.5624/isd.2017.47.4.241'),
    'Jepsen1963': ('Jepsen A. Root surface measurement and a method for X-ray determination of root surface area. Acta Odontol Scand. 1963;21(1):35-46. (not read; quoted)', 'https://doi.org/10.3109/00016356309019777'),
    'Collum2019': ('Wang XM, Ma LZ, Wang J, Xue H. The crown-root morphology of central incisors in different skeletal malocclusions assessed with cone-beam computed tomography. Prog Orthod. 2019;20(1):20.', 'https://doi.org/10.1186/s40510-019-0272-2'),
    'Wang2022': ('Wang XM, Ma LZ, Yan MF, Zheng J, Wang M, Hui X. The variation in crown-root morphology of anterior teeth assessed with cone-beam computed tomography. Dental Press J Orthod. 2022;27(1):e222079.', 'https://doi.org/10.1590/2177-6709.27.1.e222079.oar'),
    'Cohen': ("Cohen's Pathways of the Pulp (edition, editors and year not recorded). Tables of apical anatomy compiled from Mizutani, Morfis and Vertucci.", ''),
    'Plascencia2017': ('Plascencia H, Cruz Á, Palafox-Sánchez CA, Díaz M, López C, Bramante CM, et al. Micro-CT study of the root canal anatomy of maxillary canines. J Clin Exp Dent. 2017;9(10):e1230-e1236.', 'https://doi.org/10.4317/jced.54235'),
    'Amardeep2014': ('Somalinga Amardeep N, Raghu S, Natanasabapathy V. Root canal morphology of permanent maxillary and mandibular canines in Indian population using cone beam computed tomography. Anat Res Int. 2014;2014:731859.', 'https://doi.org/10.1155/2014/731859'),
    'BlascoMoreno2024': ("Blasco-Moreno S, García-Campos C, Zanolli C, Gil-Donoso E, Oettlé A, Modesto-Mata M, et al. Inter- and intrapopulation variability of dental tissue proportions of European and African modern human populations' permanent canines. Anthropol Sci. 2024;132(1):47-57.", 'https://doi.org/10.1537/ase.2307141'),
    'Lee2016': ('Lee WC, Ni CW, Lin FG, Chiang CY, Li CH, Chiu HC, et al. Crown morphology of the mandibular first molars with distolingual roots. J Dent Sci. 2016;11(2):189-195.', 'https://doi.org/10.1016/j.jds.2015.07.007'),
    'IOS2024': ('Hao J, Kang Y, Wei S, Wang J, Wang H. 3D intraoral scanning techniques support the effects of crown morphology on dental caries. BMC Oral Health. 2024;24(1):549.', 'https://doi.org/10.1186/s12903-024-04292-9'),
    'Kono2004': ('Kono RT. Molar enamel thickness and distribution patterns in extant great apes and humans: new insights based on a 3-dimensional whole crown perspective. Anthropol Sci. 2004;112(2):121-146.', 'https://doi.org/10.1537/ase.03106'),
    'SuwaKono2005': ('Suwa G, Kono RT. A micro-CT based study of linear enamel thickness in the mesial cusp section of human molars: reevaluation of methodology and assessment of within-tooth, serial, and individual variation. Anthropol Sci. 2005;113(3):273-289.', 'https://doi.org/10.1537/ase.050118'),
    'Deutsch2004': ('Deutsch AS, Musikant BL. Morphological measurements of anatomic landmarks in human maxillary and mandibular molar pulp chambers. J Endod. 2004;30(6):388-390.', 'https://doi.org/10.1097/00004770-200406000-00003'),
    'Meyer2026': ('Meyer M, Jonker CH, Rajbaran-Singh S, Foschi F, Oettlé AC. Pulpal chamber floor thickness of first molars in a Black South African sample. Oral. 2026;6(2):33.', 'https://doi.org/10.3390/oral6020033'),
    'OrificeReview2023': ('Al-Rammahi HM, Chai WL, Nabhan MS, Ahmed HMA. Root and canal anatomy of mandibular first molars using micro-computed tomography: a systematic review. BMC Oral Health. 2023;23(1):339. Primary studies cited for the values: Gu, Moe, De-Deus, Harris, Lee.', 'https://doi.org/10.1186/s12903-023-03036-5'),
    'WangD2025': ('Wang D, Wang R, Xu H, Zhang Q, Guo Y. Prevalence and morphology of middle mesial canals in mandibular first molars and their relationship with anatomical aspects of the mesial root: a CBCT analysis. BMC Oral Health. 2025;25(1):147.', 'https://doi.org/10.1186/s12903-025-05533-1'),
    'Gambarini2018': ('Gambarini G, Ropini P, Piasecki L, Costantini R, Carneiro E, Testarelli L, et al. A preliminary assessment of a new dedicated endodontic software for use with CBCT images to evaluate the canal complexity of mandibular molars. Int Endod J. 2018;51(3):259-268.', 'https://doi.org/10.1111/iej.12845'),
    'Tang2025': ('Tang Y, Qiu Y, Zhang P, Wang L, Fan J, Zhou W, et al. A micro-computed tomographic study of the anatomic danger zone in mesial roots of permanent mandibular first and second molars. BMC Oral Health. 2025;25(1):297.', 'https://doi.org/10.1186/s12903-025-05675-2'),
    'Bolbolian2023': ('Bolbolian M, Ramezani M, Valadabadi M, Alizadeh A, Tofangchiha M, Ghonche MRA, et al. Dentin thickness of the danger zone in the mesial roots of the mandibular molars: a cone beam computed tomography analysis. Front Biosci (Schol Ed). 2023;15(1):3.', 'https://doi.org/10.31083/j.fbs1501003'),
    'Qiu2024': ('Qiu Y, Tang Y, Zhang P, Li J, Gu Y. Investigation of the furcation morphology of permanent mandibular first molars by using micro-computed tomography. BMC Oral Health. 2024;24(1):1150.', 'https://doi.org/10.1186/s12903-024-04892-5'),
    'Wang2019': ('Wang X, Zhang Y, Li X, Huang Z, Cui M, Huang Z, et al. Biometric analysis of apical surgery-related anatomy of mandibular first molars: a cone-beam computed tomography study in a Mongoloid population. J Int Med Res. 2020;48(4):300060519892396.', 'https://doi.org/10.1177/0300060519892396'),
}
OWN_UNREAD = {'Jepsen1963'}    # sources above that were quoted, not read
HOW = {    # key: how the source was read
    'Wheeler': 'textbook table and text as reproduced in a secondary online copy, read',
    'Woelfel': 'textbook as reproduced in a secondary online copy, read',
    'Magne2003': 'read (details not recorded)',
    'BaHattab2025': 'read (details not recorded)',
    'AlZahawi2023': 'read (details not recorded)',
    'Janosi2024': 'read (details not recorded)',
    'Atsu2005': 'read (details not recorded)',
    'Sturdevant': 'textbook chapter as reproduced in a secondary online copy, read',
    'ProximalReview': 'article text as reproduced in a secondary online copy, read',
    'Kohok2025': 'read (details not recorded)',
    'Wu2000': "values read as tabulated in a textbook (Cohen's Pathways of the Pulp)",
    'BOR2022': 'read (details not recorded)',
    'Sojcic2023': 'read (details not recorded)',
    'Suteerapongpun2017': 'read (details not recorded)',
    'Jepsen1963': 'widely quoted values, not read',
    'Collum2019': 'read (details not recorded)',
    'Wang2022': 'read (details not recorded)',
    'Cohen': 'textbook tables, read',
    'Plascencia2017': 'read (details not recorded)',
    'Amardeep2014': 'read (details not recorded)',
    'BlascoMoreno2024': 'read (details not recorded)',
    'Lee2016': 'read (details not recorded)',
    'IOS2024': 'read (details not recorded)',
    'Kono2004': 'read (details not recorded)',
    'SuwaKono2005': 'read (details not recorded)',
    'Deutsch2004': 'read (details not recorded)',
    'Meyer2026': 'read (details not recorded)',
    'OrificeReview2023': 'read (details not recorded)',
    'WangD2025': 'read (details not recorded)',
    'Gambarini2018': 'read (details not recorded)',
    'Tang2025': 'read (details not recorded)',
    'Bolbolian2023': 'read (details not recorded)',
    'Qiu2024': 'read (details not recorded)',
    'Wang2019': 'read (details not recorded)',
}
KIND = {k: v for k, v in (
    ('Wheeler', 'textbook'),
    ('Woelfel', 'textbook'),
    ('Magne2003', 'journal article'),
    ('BaHattab2025', 'journal article'),
    ('AlZahawi2023', 'journal article'),
    ('Janosi2024', 'journal article'),
    ('Atsu2005', 'journal article'),
    ('Sturdevant', 'textbook'),
    ('ProximalReview', 'review article'),
    ('Kohok2025', 'journal article'),
    ('Wu2000', 'journal article'),
    ('BOR2022', 'journal article'),
    ('Sojcic2023', 'journal article'),
    ('Suteerapongpun2017', 'journal article'),
    ('Jepsen1963', 'journal article'),
    ('Collum2019', 'journal article'),
    ('Wang2022', 'journal article'),
    ('Cohen', 'textbook'),
    ('Plascencia2017', 'journal article'),
    ('Amardeep2014', 'journal article'),
    ('BlascoMoreno2024', 'journal article'),
    ('Lee2016', 'journal article'),
    ('IOS2024', 'journal article'),
    ('Kono2004', 'journal article'),
    ('SuwaKono2005', 'journal article'),
    ('Deutsch2004', 'journal article'),
    ('Meyer2026', 'journal article'),
    ('OrificeReview2023', 'review article'),
    ('WangD2025', 'journal article'),
    ('Gambarini2018', 'journal article'),
    ('Tang2025', 'journal article'),
    ('Bolbolian2023', 'journal article'),
    ('Qiu2024', 'journal article'),
    ('Wang2019', 'journal article'),
)}

R = {}
R['incisor'] = [
    ('crown_length', 10.5, '', 'Wheeler', ''), ('crown_length', 11.2, '8.6-14.7', 'Woelfel', ''),
    ('crown_length', 10.73, 'SD 1.19', 'BaHattab2025', 'CBCT'), ('crown_length', 11.69, '', 'Magne2003', 'unworn crowns'),
    ('root_length', 13.0, '', 'Wheeler', ''), ('root_length', 13.0, '6.3-20.3', 'Woelfel', ''), ('overall_length', 23.5, '', 'Wheeler', ''),
    ('overall_length', 23.6, '16.5-32.6', 'Woelfel', ''), ('overall_length', 23.57, 'SD 2.55', 'BaHattab2025', 'CBCT'),
    ('crown_md', 8.5, '', 'Wheeler', ''), ('crown_md', 8.6, '7.1-10.5', 'Woelfel', ''), ('crown_md', 9.1, '', 'Magne2003', 'unworn crowns'),
    ('crown_fl', 7.0, '', 'Wheeler', ''), ('crown_fl', 7.1, '6.0-8.5', 'Woelfel', ''), ('cervix_md', 7.0, '', 'Wheeler', ''),
    ('cervix_md', 6.4, '5.0-8.0', 'Woelfel', ''), ('cervix_md', 6.54, '', 'Sojcic2023', 'root width at the cervical line, radiographs'),
    ('cervix_fl', 6.0, '', 'Wheeler', ''), ('cervix_fl', 6.4, '5.1-7.8', 'Woelfel', ''), ('cej_curve_mesial', 3.5, '', 'Wheeler', ''),
    ('cej_curve_mesial', 2.8, '1.4-4.8', 'Woelfel', ''), ('cej_curve_distal', 2.5, '', 'Wheeler', ''),
    ('cej_curve_distal', 2.3, '0.7-4.0', 'Woelfel', ''), ('crown_to_root_ratio', 1.16, '', 'Woelfel', 'root length over crown length'),
    ('incisal_thickness_1mm_below', 1.8, 'IQR 0.6', 'AlZahawi2023', 'incisal faciopalatal thickness, CBCT'),
    ('incisal_thickness_1mm_below', 1.75, '1.5-2', 'Woelfel', 'incisal ridge, text'),
    ('labial_surface_angle_deg', 14.44, 'SD 4.06', 'Collum2019', 'degrees'), ('labial_surface_angle_deg', 15.5, 'SD 2.9', 'Wang2022', 'degrees'),
    ('enamel_labial_1mm', 0.31, '', 'Atsu2005', 'ages 30-69'), ('enamel_labial_1mm', 0.6, 'IQR 0.2', 'AlZahawi2023', 'CBCT median'),
    ('enamel_labial_1mm', 0.48, 'SD 0.09', 'Janosi2024', 'CBCT, ages 18-40'), ('enamel_labial_3mm', 0.54, '', 'Atsu2005', 'ages 30-69'),
    ('enamel_labial_3mm', 0.8, 'IQR 0.3', 'AlZahawi2023', 'CBCT median'), ('enamel_labial_3mm', 0.82, 'SD 0.16', 'Janosi2024', 'CBCT, ages 18-40'),
    ('enamel_labial_5mm', 0.75, '', 'Atsu2005', 'ages 30-69'), ('enamel_labial_5mm', 0.9, 'IQR 0.3', 'AlZahawi2023', 'CBCT median'),
    ('enamel_lingual_5mm', 0.7, 'IQR 0.3', 'AlZahawi2023', 'palatal, CBCT median'),
    ('enamel_over_dentin_tip', 2.0, '', 'Sturdevant', 'enamel at the incisal ridge, about 2 mm'),
    ('enamel_proximal_mesial', 0.89, '0.80-0.98', 'ProximalReview', 'at the contact'),
    ('enamel_proximal_distal', 0.95, '0.81-1.10', 'ProximalReview', 'at the contact'),
    ('edge_to_pulp_roof', 5.02, 'SD 0.77', 'Kohok2025', 'CBCT, ages 18-25'),
    ('pulp_volume_mm3', 8.4, 'SD 4.62', 'BOR2022', 'micro-CT canal volume, age unknown'),
    ('pulp_volume_mm3', 5.61, 'SD 2.04', 'BaHattab2025', 'CBCT, mean age 24'), ('pulp_surface_area_mm2', 42.29, 'SD 13.28', 'BOR2022', 'micro-CT'),
    ('pulp_md_cej', 2.25, '', 'Sojcic2023', 'young teeth, radiographs'), ('canal_fl_1mm', 0.34, '', 'Wu2000', 'median'),
    ('canal_fl_1mm', 0.5, '', 'BOR2022', 'major diameter'), ('canal_md_1mm', 0.3, '', 'Wu2000', 'median'),
    ('canal_md_1mm', 0.41, '', 'BOR2022', 'minor diameter'), ('canal_fl_2mm', 0.47, '', 'Wu2000', ''), ('canal_fl_2mm', 0.57, '', 'BOR2022', 'major'),
    ('canal_md_2mm', 0.36, '', 'Wu2000', ''), ('canal_md_2mm', 0.46, '', 'BOR2022', 'minor'), ('canal_fl_3mm', 0.68, '', 'BOR2022', 'major'),
    ('canal_md_3mm', 0.52, '', 'BOR2022', 'minor'), ('canal_fl_5mm', 0.76, '', 'Wu2000', ''), ('canal_fl_5mm', 0.87, '', 'BOR2022', 'major'),
    ('canal_md_5mm', 0.54, '', 'Wu2000', ''), ('canal_md_5mm', 0.67, '', 'BOR2022', 'minor'),
    ('canal_end_to_apex', 0.86, '', 'Cohen', 'apex to the apical constriction'), ('wall_mesial_cej', 2.58, 'SD 0.4', 'AriliOzturk2024', 'sectioned teeth'),
    ('wall_mesial_cej', 2.08, '', 'Sojcic2023', 'young teeth'), ('wall_distal_cej', 2.48, 'SD 0.4', 'AriliOzturk2024', ''),
    ('wall_distal_cej', 2.2, '', 'Sojcic2023', 'young teeth'), ('wall_facial_cej', 2.75, 'SD 0.3', 'AriliOzturk2024', ''),
    ('wall_lingual_cej', 3.0, 'SD 0.3', 'AriliOzturk2024', ''), ('wall_mesial_midway_to_4mm', 2.16, 'SD 0.3', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'),
    ('wall_distal_midway_to_4mm', 2.06, 'SD 0.3', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'), ('wall_facial_midway_to_4mm', 2.45, 'SD 0.2', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'),
    ('wall_lingual_midway_to_4mm', 2.58, 'SD 0.2', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'), ('root_md_4mm_from_apex', 3.65, '', 'Sojcic2023', 'radiographs'),
    ('root_md_1mm_from_apex', 1.83, '', 'Sojcic2023', 'radiographs'), ('root_surface_area_mm2', 202.08, 'SD 33.31', 'Suteerapongpun2017', 'CBCT'),
    ('root_surface_area_mm2', 204.0, '', 'Jepsen1963', 'not read'),
]
R['canine'] = [
    ('crown_length', 10.0, '', 'Wheeler', ''), ('crown_length', 10.6, '8.2-13.6', 'Woelfel', ''),
    ('crown_length', 10.83, '', 'Magne2003', 'unworn crowns'), ('crown_length', 9.61, '', 'Amardeep2014', 'CBCT'),
    ('root_length', 17.0, '', 'Wheeler', ''), ('root_length', 16.5, '10.8-28.5', 'Woelfel', ''),
    ('root_length', 16.32, 'SD 2.27', 'Plascencia2017', 'micro-CT'), ('root_length', 16.82, '', 'Amardeep2014', 'CBCT'),
    ('overall_length', 27.0, '', 'Wheeler', ''), ('overall_length', 26.4, '20.0-38.4', 'Woelfel', ''), ('crown_md', 7.5, '', 'Wheeler', ''),
    ('crown_md', 7.6, '6.3-9.5', 'Woelfel', ''), ('crown_md', 7.9, '', 'Magne2003', 'unworn crowns'), ('crown_fl', 8.0, '', 'Wheeler', ''),
    ('crown_fl', 8.1, '6.7-10.7', 'Woelfel', ''), ('cervix_md', 5.5, '', 'Wheeler', ''), ('cervix_md', 5.6, '3.6-7.3', 'Woelfel', ''),
    ('cervix_md', 4.79, 'SD 0.63', 'Amardeep2014', 'root at the cervical line, CBCT'), ('cervix_fl', 7.0, '', 'Wheeler', ''),
    ('cervix_fl', 7.6, '6.1-10.4', 'Woelfel', ''), ('cervix_fl', 7.26, 'SD 0.68', 'Amardeep2014', 'root at the cervical line, CBCT'),
    ('cej_curve_mesial', 2.5, '', 'Wheeler', ''), ('cej_curve_mesial', 2.1, '0.3-4.0', 'Woelfel', ''), ('cej_curve_distal', 1.5, '', 'Wheeler', ''),
    ('cej_curve_distal', 1.4, '0.2-3.5', 'Woelfel', ''), ('crown_to_root_ratio', 1.56, '', 'Woelfel', 'root length over crown length'),
    ('labial_surface_angle_deg', 20.1, 'SD 3.7', 'Wang2022', 'degrees'),
    ('enamel_average_thickness', 0.87, 'SD 0.13', 'BlascoMoreno2024', 'enamel volume over junction area, European'),
    ('enamel_average_thickness', 0.97, 'SD 0.15', 'BlascoMoreno2024', 'African'),
    ('enamel_volume_mm3', 119.3, 'SD 31.67', 'BlascoMoreno2024', 'European men'),
    ('enamel_volume_mm3', 100.44, 'SD 19.48', 'BlascoMoreno2024', 'European women'),
    ('dej_area_mm2', 140.16, 'SD 16.70', 'BlascoMoreno2024', 'European men'),
    ('dej_area_mm2', 111.65, 'SD 12.38', 'BlascoMoreno2024', 'European women'),
    ('enamel_surface_area_mm2', 197.04, '', 'BlascoMoreno2024', 'European men'),
    ('enamel_surface_area_mm2', 165.42, '', 'BlascoMoreno2024', 'European women'),
    ('crown_dentin_pulp_volume_mm3', 150.26, 'SD 22.27', 'BlascoMoreno2024', 'European men'),
    ('crown_dentin_pulp_volume_mm3', 106.18, 'SD 20.06', 'BlascoMoreno2024', 'European women'),
    ('enamel_proximal_mesial', 0.98, '0.86-1.10', 'ProximalReview', 'at the contact'),
    ('enamel_proximal_distal', 1.04, '0.86-1.22', 'ProximalReview', 'at the contact'),
    ('edge_to_pulp_roof', 4.9, 'SD 1.11', 'Kohok2025', 'CBCT, ages 18-25'), ('pulp_volume_mm3', 14.46, 'SD 5.27', 'BOR2022', 'micro-CT canal volume'),
    ('pulp_volume_mm3', 12.44, 'SD 6.60', 'Plascencia2017', 'micro-CT'), ('pulp_surface_area_mm2', 66.2, 'SD 18.82', 'BOR2022', 'micro-CT'),
    ('canal_fl_1mm', 0.31, '', 'Wu2000', 'median'), ('canal_fl_1mm', 0.47, '', 'BOR2022', 'major diameter'), ('canal_md_1mm', 0.29, '', 'Wu2000', ''),
    ('canal_md_1mm', 0.37, '', 'BOR2022', 'minor'), ('canal_fl_2mm', 0.58, '', 'Wu2000', ''), ('canal_fl_2mm', 0.55, '', 'BOR2022', 'major'),
    ('canal_md_2mm', 0.44, '', 'Wu2000', ''), ('canal_md_2mm', 0.43, '', 'BOR2022', 'minor'), ('canal_fl_3mm', 0.63, '', 'BOR2022', 'major'),
    ('canal_md_3mm', 0.49, '', 'BOR2022', 'minor'), ('canal_fl_5mm', 0.63, '', 'Wu2000', ''), ('canal_fl_5mm', 0.89, '', 'BOR2022', 'major'),
    ('canal_md_5mm', 0.5, '', 'Wu2000', ''), ('canal_md_5mm', 0.6, '', 'BOR2022', 'minor'),
    ('canal_end_to_apex', 1.01, '', 'Cohen', 'apex to the apical constriction'),
    ('root_fl_5mm', 6.56, 'SD 0.75', 'Amardeep2014', '5 mm below the cervical line, CBCT'), ('root_md_5mm', 3.9, 'SD 0.58', 'Amardeep2014', ''),
    ('root_fl_10mm', 5.28, 'SD 0.73', 'Amardeep2014', '10 mm below the cervical line'), ('root_md_10mm', 3.2, 'SD 0.58', 'Amardeep2014', ''),
    ('wall_mesial_cej', 2.49, 'SD 0.3', 'AriliOzturk2024', 'sectioned teeth'), ('wall_distal_cej', 2.38, 'SD 0.4', 'AriliOzturk2024', ''),
    ('wall_facial_cej', 3.12, 'SD 0.4', 'AriliOzturk2024', ''), ('wall_lingual_cej', 3.39, 'SD 0.4', 'AriliOzturk2024', ''),
    ('wall_mesial_midway_to_4mm', 1.97, 'SD 0.3', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'), ('wall_distal_midway_to_4mm', 1.86, 'SD 0.4', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'),
    ('wall_facial_midway_to_4mm', 2.81, 'SD 0.3', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'), ('wall_lingual_midway_to_4mm', 3.17, 'SD 0.5', 'AriliOzturk2024', 'halfway between the cervical line and 4 mm from the apex'),
    ('root_surface_area_mm2', 259.59, 'SD 58.86', 'Suteerapongpun2017', 'CBCT'), ('root_surface_area_mm2', 273.0, '', 'Jepsen1963', 'not read'),
]
R['molar'] = [
    ('crown_length', 7.5, '', 'Wheeler', ''), ('crown_length', 7.7, '6.1-9.6', 'Woelfel', ''),
    ('crown_length', 7.88, 'SD 1.08', 'BaHattab2025', 'CBCT, mesial'), ('mesial_root_length', 14.0, '', 'Wheeler', ''),
    ('mesial_root_length', 14.0, '10.6-20.0', 'Woelfel', ''), ('distal_root_length', 13.0, '', 'Wheeler', ''),
    ('distal_root_length', 13.0, '8.1-17.7', 'Woelfel', ''), ('overall_length', 21.5, '', 'Wheeler', ''),
    ('overall_length', 20.9, '17.0-27.7', 'Woelfel', ''), ('crown_md', 11.0, '', 'Wheeler', ''), ('crown_md', 11.4, '9.8-14.5', 'Woelfel', ''),
    ('crown_md', 11.13, 'SD 0.40', 'Lee2016', 'casts'), ('crown_md', 11.64, 'SD 0.63', 'IOS2024', 'intraoral scans'),
    ('crown_fl', 10.5, '', 'Wheeler', ''), ('crown_fl', 10.2, '8.9-13.7', 'Woelfel', ''), ('crown_fl', 10.47, 'SD 0.27', 'Lee2016', 'casts'),
    ('crown_fl', 10.94, 'SD 0.54', 'IOS2024', ''), ('cervix_md', 9.0, '', 'Wheeler', ''), ('cervix_md', 9.2, '7.7-12.4', 'Woelfel', ''),
    ('cervix_fl', 9.0, '', 'Wheeler', ''), ('cervix_fl', 9.0, '7.3-11.6', 'Woelfel', ''), ('cej_curve_mesial', 1.0, '', 'Wheeler', ''),
    ('cej_curve_mesial', 0.5, '0.0-1.6', 'Woelfel', ''), ('cej_curve_distal', 0.0, '', 'Wheeler', ''),
    ('cej_curve_distal', 0.2, '0.0-1.2', 'Woelfel', ''), ('intercusp_mb_ml', 5.47, 'SD 0.45', 'Lee2016', 'cusp tip to cusp tip'),
    ('intercusp_db_dl', 6.22, 'SD 0.47', 'Lee2016', ''), ('intercusp_mb_db', 4.27, 'SD 0.38', 'Lee2016', ''),
    ('intercusp_ml_dl', 5.49, 'SD 0.51', 'Lee2016', ''), ('intercusp_db_d', 3.48, 'SD 0.42', 'Lee2016', ''),
    ('intercusp_mb_dl', 7.89, 'SD 0.45', 'Lee2016', ''), ('intercusp_db_ml', 7.05, 'SD 0.44', 'Lee2016', ''),
    ('central_fossa_below_ml_cusp', 2.27, 'SD 0.66', 'IOS2024', 'deepest groove below the highest cusp tip'),
    ('lingual_cusp_above_buccal', 1.0, '', 'Wheeler', 'about 1 mm, text'), ('enamel_volume_mm3', 279.4, 'SD 37.7', 'Kono2004', 'micro-CT, unworn'),
    ('dej_area_mm2', 211.9, 'SD 23.7', 'Kono2004', ''),
    ('enamel_average_thickness', 1.32, 'SD 0.122', 'Kono2004', 'enamel volume over junction area'),
    ('crown_dentin_pulp_volume_mm3', 304.6, 'SD 47.3', 'Kono2004', ''),
    ('enamel_cusp_tip_mb', 0.94, 'SD 0.16', 'SuwaKono2005', 'linear, mesial cusp section'),
    ('enamel_cusp_tip_mb', 1.58, 'SD 0.26', 'BaHattab2025', 'junction to cusp tip, CBCT'),
    ('enamel_cusp_tip_ml', 1.12, 'SD 0.16', 'SuwaKono2005', 'linear, mesial cusp section'),
    ('enamel_lateral_buccal_mesial_cusps', 1.62, 'SD 0.13', 'SuwaKono2005', 'greatest lateral thickness'),
    ('enamel_lateral_lingual_mesial_cusps', 1.44, 'SD 0.11', 'SuwaKono2005', 'greatest lateral thickness'),
    ('enamel_occlusal_basin_mean', 1.39, 'SD 0.13', 'Kono2004', 'occlusal basin, first and second molars'),
    ('enamel_proximal_mesial', 1.37, '1.28-1.46', 'ProximalReview', 'at the contact'),
    ('enamel_proximal_distal', 1.44, '1.40-1.47', 'ProximalReview', 'at the contact'), ('cusp_to_pulp_roof', 6.36, 'SD 0.93', 'Deutsch2004', ''),
    ('cusp_to_pulp_floor', 7.95, 'SD 0.79', 'Deutsch2004', ''), ('chamber_height', 1.57, 'SD 0.68', 'Deutsch2004', ''),
    ('chamber_height', 1.92, 'SD 0.59', 'BaHattab2025', 'CBCT, mid-chamber'), ('pulp_floor_to_furcation', 2.96, 'SD 0.78', 'Deutsch2004', ''),
    ('pulp_floor_to_furcation', 2.66, '', 'Meyer2026', 'micro-CT'), ('pulp_roof_to_furcation', 4.55, 'SD 0.91', 'Deutsch2004', ''),
    ('cusp_to_furcation', 10.9, 'SD 1.21', 'Deutsch2004', ''), ('chamber_md_roof', 4.92, 'SD 0.70', 'BaHattab2025', 'CBCT'),
    ('chamber_md_floor', 4.09, 'SD 0.57', 'BaHattab2025', 'CBCT'), ('floor_to_mesial_horn', 3.81, 'SD 0.79', 'BaHattab2025', 'CBCT'),
    ('floor_to_distal_horn', 2.91, 'SD 0.69', 'BaHattab2025', 'CBCT'),
    ('pulp_chamber_volume_mm3', 7.77, 'SD 2.76', 'BaHattab2025', 'CBCT, ages 18-40; too small for the widths and heights that the same study reports, which give 24 mm3 or more'),
    ('orifice_mb_ml', 2.35, '', 'OrificeReview2023', 'at the pulp floor (Gu)'),
    ('orifice_mb_ml', 2.6, 'SD 0.41', 'OrificeReview2023', '1.5 mm above the furcation (Moe)'),
    ('orifice_mb_ml', 3.62, 'SD 0.51', 'WangD2025', 'CBCT'),
    ('orifice_mb_ml', 3.76, 'SD 0.89', 'OrificeReview2023', 'at the cervical line (De-Deus)'),
    ('canal_length_mb', 13.15, 'SD 1.21', 'Gambarini2018', 'orifice to foramen'), ('canal_mb_bl_1mm', 0.4, '', 'Wu2000', 'median'),
    ('canal_mb_bl_2mm', 0.42, '', 'Wu2000', ''), ('canal_mb_bl_5mm', 0.64, '', 'Wu2000', ''), ('canal_mb_md_1mm', 0.21, '', 'Wu2000', ''),
    ('canal_mb_md_2mm', 0.26, '', 'Wu2000', ''), ('canal_mb_md_5mm', 0.32, '', 'Wu2000', ''), ('canal_ml_bl_1mm', 0.38, '', 'Wu2000', ''),
    ('canal_ml_bl_2mm', 0.44, '', 'Wu2000', ''), ('canal_ml_bl_5mm', 0.61, '', 'Wu2000', ''), ('canal_ml_md_1mm', 0.28, '', 'Wu2000', ''),
    ('canal_ml_md_2mm', 0.24, '', 'Wu2000', ''), ('canal_ml_md_5mm', 0.35, '', 'Wu2000', ''), ('canal_distal_bl_1mm', 0.46, '', 'Wu2000', ''),
    ('canal_distal_bl_2mm', 0.5, '', 'Wu2000', ''), ('canal_distal_bl_5mm', 1.07, '', 'Wu2000', ''), ('canal_distal_md_1mm', 0.35, '', 'Wu2000', ''),
    ('canal_distal_md_2mm', 0.34, '', 'Wu2000', ''), ('canal_distal_md_5mm', 0.59, '', 'Wu2000', ''),
    ('root_trunk_buccal', 3.0, '', 'Wheeler', 'about 3 mm'), ('root_trunk_lingual', 4.0, '', 'Wheeler', 'about 4 mm'),
    ('furcation_below_facial_cej', 2.99, 'SD 0.53', 'Qiu2024', 'root trunk length, micro-CT'),
    ('mesial_root_md_greatest_2mm_below_furcation', 2.81, 'SD 0.31', 'WangD2025', 'at furcation level'),
    ('mesial_root_bl_2mm_below_furcation', 8.03, 'SD 0.41', 'WangD2025', 'at furcation level'),
    ('mesial_root_md_3mm_above_apex', 2.78, 'SD 0.64', 'Wang2019', 'CBCT'), ('mesial_root_bl_3mm_above_apex', 5.66, 'SD 0.91', 'Wang2019', ''),
    ('distal_root_md_3mm_above_apex', 2.99, 'SD 0.68', 'Wang2019', ''), ('distal_root_bl_3mm_above_apex', 5.39, 'SD 0.94', 'Wang2019', ''),
    ('mesial_root_distal_concavity', 0.7, 'SD 0.16', 'Qiu2024', 'greatest depth, micro-CT'),
    ('dentin_mb_furcal_wall_1mm_below_furcation', 1.03, 'SD 0.14-0.26', 'Tang2025', 'thinnest wall towards the furcation'),
    ('dentin_mb_furcal_wall_2mm_below_furcation', 0.95, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_mb_furcal_wall_3mm_below_furcation', 0.96, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_mb_furcal_wall_4mm_below_furcation', 0.91, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_mb_furcal_wall_5mm_below_furcation', 0.95, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_ml_furcal_wall_2mm_below_furcation', 1.01, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_ml_furcal_wall_4mm_below_furcation', 0.91, 'SD 0.14-0.26', 'Tang2025', ''),
    ('dentin_mb_outer_wall_2mm_below_furcation', 1.22, 'SD 0.14-0.26', 'Tang2025', 'mesial wall'),
    ('dentin_mb_outer_wall_4mm_below_furcation', 1.04, 'SD 0.14-0.26', 'Tang2025', 'mesial wall'),
    ('danger_zone_min_mb', 0.89, 'SD 0.26', 'Bolbolian2023', 'thinnest furcal wall, 0-5 mm below the furcation'),
    ('root_surface_area_mm2', 431.0, '', 'Jepsen1963', 'not read'),
]


# ---------------------------------------------------------------------------------------------
# All sixteen tooth types (2026-11-18). The first three keep the entries above under their type keys;
# the thirteen teeth added later, and tables that cover every tooth, come from the literature search
# recorded in research/*.json (each entry: what was measured, how, on whom, and whether the source
# was read or only quoted), cleaned for publication as the module's docstring says.
import json as _json, os as _os, re as _re

R['max_central'] = R.pop('incisor'); R['max_canine'] = R.pop('canine'); R['man_m1'] = R.pop('molar')
RESEARCH = ('anterior', 'premolars', 'maxillary_molars', 'mandibular_molars_and_all', 'woelfel_tables', 'wheeler_tables',
            'molar_pulp_root', 'anterior_premolar_pulp_root', 'crown_form', 'edj_enamel')     # the second line was gathered in December 2026
# Measurement keys of the research records renamed to the keys measure.py uses. Every entry must be used by some
# recorded value (checked when the records are loaded), so that a key that disappears is noticed.
KEYMAP = {'furcation_below_cej': 'furcation_below_facial_cej', 'edj_surface_area_mm2': 'dej_area_mm2'}
MIDPOINT_SOURCES = {   # studies that measured from another landmark than the one their key names
    'Joshi2019': {'cusp_to_pulp_roof': 'cuspmid_to_pulp_roof', 'cusp_to_pulp_floor': 'cuspmid_to_pulp_floor', 'cusp_to_furcation': 'cuspmid_to_furcation'},   # midpoint between the cusp tips
    'Azim2014': {'cusp_to_pulp_roof': 'fossa_to_pulp_roof', 'cusp_to_pulp_floor': 'fossa_to_pulp_floor', 'cusp_to_furcation': 'fossa_to_furcation'},          # central fossa
    'AriliOzturk2024': {'wall_%s_%s' % (w_, a_): 'wall_%s_%s' % (w_, b_) for w_ in ('mesial', 'distal', 'facial', 'lingual')                               # 4 mm from the apex,
                        for a_, b_ in (('apical_third', '4mm_from_apex'), ('mid_root', 'midway_to_4mm'))}}                                              # and midway from the cervical line to there
# Source keys are global: a key may appear in more than one research file only if it is listed here and every file
# gives it the same citation, link, reading and kind. Any other repeated key stops the loading.
SHARED_SOURCES = {'Park2017': ('premolars', 'mandibular_molars_and_all')}
# Where two works would otherwise share a key, the research file's key is given another one here:
# {(research file, key in that file): key used everywhere else}. Empty: every key is unique as recorded.
ALIASES = {}
MORPHOLOGY = {}          # tooth key -> [(fact, source)]: form facts the designs follow
MATERIAL_ENTRIES = []    # recorded material and optical properties gathered for every tissue
UNREAD = set(OWN_UNREAD)           # sources quoted from another publication rather than read


def normal_spread(spread, value):
    """A published spread in the form the comparison understands: 'SD x', 'IQR x', 'lo-hi' or ''."""
    s = str(spread or '').strip()
    if not s or 'design' in s:
        return ''
    m = _re.search(r'SD\s*~?\s*([\d.]+)', s)
    if m:
        return 'SD ' + m.group(1)
    m = _re.search(r'IQR\s*([\d.]+)', s)
    if m:
        return 'IQR ' + m.group(1)
    m = _re.search(r'CV\s*([\d.]+)\s*%', s)
    if m:
        return 'SD %.2f' % (float(value) * float(m.group(1)) / 100.0)
    if 'CI' in s or s.startswith('SE'):
        return ''
    m = _re.match(r'([\d.]+)\s*-\s*([\d.]+)', s)
    if m and float(m.group(1)) <= float(value) <= float(m.group(2)):
        return '%s-%s' % (m.group(1), m.group(2))
    return ''


def _load_research():
    here = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'research')
    origin = {sk: 'references.py' for sk in SOURCES}
    keymap_used, midpoint_used, aliases_used, seen_in = set(), set(), set(), {}
    for name in RESEARCH:
        path = _os.path.join(here, name + '.json')
        if not _os.path.exists(path):
            raise FileNotFoundError('research record missing: %s (references.RESEARCH lists it)' % path)
        with open(path, encoding='utf-8') as fh:
            d = _json.load(fh)
        local = {}
        for sk, sv in d['sources'].items():
            title = sv.get('citation', sk); url = sv.get('link', sv.get('url', '')) or ''
            gk = ALIASES.get((name, sk), sk)
            if (name, sk) in ALIASES:
                aliases_used.add((name, sk))
            entry = (title + ('' if sv.get('read', True) else ' (not read; quoted)'), url)
            if gk in SOURCES:
                shared = SHARED_SOURCES.get(gk, ())
                same = SOURCES[gk] == entry and HOW.get(gk) == sv.get('how', '') and KIND.get(gk) == sv.get('kind', '')
                if not (name in shared and origin[gk] in shared and same):
                    raise ValueError('source key %r of research/%s.json is already used by %s%s; give one of them another key '
                                     '(references.ALIASES) or list it in references.SHARED_SOURCES'
                                     % (gk, name, origin[gk], '' if same else ' for a different citation'))
            SOURCES[gk] = entry
            HOW[gk] = sv.get('how', ''); KIND[gk] = sv.get('kind', '')
            origin.setdefault(gk, name)
            if not sv.get('read', True):
                UNREAD.add(gk)
            local[sk] = gk
            seen_in.setdefault(gk, []).append(name)
        for tooth, block in d['teeth'].items():
            for e in block.get('dimensions', []):
                tk = e.get('tooth', tooth)
                if tk == 'all' or not isinstance(e.get('value'), (int, float)):
                    continue
                if e['key'] in KEYMAP:
                    keymap_used.add(e['key'])
                key = KEYMAP.get(e['key'], e['key'])
                if key in MIDPOINT_SOURCES.get(e['source'], {}):
                    midpoint_used.add((e['source'], key))
                key = MIDPOINT_SOURCES.get(e['source'], {}).get(key, key)
                if name == 'wheeler_tables':
                    # Wheeler's chapter tables as read on 2026-11-18. A mandibular molar's table gives one root length
                    # without naming the root; the first molar's two lengths are already recorded above. A value the
                    # same table already supplied by another route (an excerpt, a quotation) is not recorded twice.
                    if tk == 'man_m1' and key == 'root_length':
                        continue
                    if tk in ('man_m2', 'man_m3') and key == 'root_length':
                        key = 'root_length_mean'
                    if any(k_ == key and abs(v_ - float(e['value'])) < 1e-9 and 'wheeler' in (s_ + ' ' + SOURCES.get(s_, ('',))[0]).lower()
                           for k_, v_, _sp, s_, _n in R.get(tk, [])):
                        continue
                raw = str(e.get('spread') or '')
                spread = normal_spread(raw, e['value'])
                note = str(e.get('note') or '')
                if raw and raw != spread:
                    note = (note + ' ' if note else '') + '[published: %s]' % raw
                R.setdefault(tk, []).append((key, float(e['value']), spread, local.get(e['source'], e['source']), note))
            for f in block.get('morphology', []):
                MORPHOLOGY.setdefault(f.get('tooth', tooth), []).append((f['fact'], local.get(f.get('source'), f.get('source'))))
            for e in block.get('materials', []):
                MATERIAL_ENTRIES.append(dict(e, source=local.get(e.get('source'), e.get('source'))))
    unused = sorted(set(KEYMAP) - keymap_used)
    unused += sorted('%s: %s' % (s_, k_) for s_, m_ in MIDPOINT_SOURCES.items() for k_ in m_ if (s_, k_) not in midpoint_used)
    unused += sorted('alias %s/%s' % a_ for a_ in set(ALIASES) - aliases_used)
    unused += sorted('shared %s' % k_ for k_, files in SHARED_SOURCES.items() if tuple(seen_in.get(k_, ())) != tuple(files))
    if unused:
        raise ValueError('entries of references.py that no research record uses any more: %s' % ', '.join(unused))


def orphaned_sources():
    """Source keys that nothing uses: no recorded value, form fact or material entry cites them and no note, fact or
    other source's reading names them. Should be empty (the tests and make_library.py check it)."""
    cited = {s_ for rows in R.values() for *_, s_, _n in rows}
    cited |= {s_ for facts in MORPHOLOGY.values() for _f, s_ in facts}
    cited |= {e.get('source') for e in MATERIAL_ENTRIES}
    text = '\n'.join([n for rows in R.values() for *_, n in rows] + [f for facts in MORPHOLOGY.values() for f, _s in facts] +
                     [str(e.get('note', '')) for e in MATERIAL_ENTRIES])
    out = []
    for sk in sorted(SOURCES):
        if sk in cited or _re.search(r'\b%s\b' % _re.escape(sk), text):
            continue
        if any(_re.search(r'\b%s\b' % _re.escape(sk), h) for k_, h in HOW.items() if k_ != sk):
            continue
        out.append(sk)
    return out


_load_research()
