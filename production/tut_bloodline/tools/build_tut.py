"""Shot plan for the Tutankhamun bloodline film -> shots.json (read by film.py).

Rows: (sentence, key[, move[, n[, extra]]]). Key prefixes:
  L: Library of Congress photo   M: Met Open Access object   P: Pexels photo (today)   I: Internet Archive plate (1907)
  G: graphic (build/gfx)         V: AI reconstruction clip (build/clips)              MAP: satellite map (build/maps)
Real images carry a label the first time they appear; AI clips and graphics carry none (reconstructions are disclosed
in the description). Several rows for one sentence split its time by n.
"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(os.path.join(ROOT, 'photos', f)))
LOCC, METC, PXC = J('loc_credits.json'), J('met_credits.json'), J('px_credits.json')

IN, OUT = ([0.04, 0.04, 0.96, 0.96], [0.14, 0.12, 0.86, 0.88]), ([0.14, 0.12, 0.86, 0.88], [0.03, 0.03, 0.97, 0.97])
PL, PR = ([0.0, 0.08, 0.72, 0.92], [0.28, 0.08, 1.0, 0.92]), ([0.28, 0.08, 1.0, 0.92], [0.0, 0.08, 0.72, 0.92])
def C(x0, y0, x1, y1, z=0.9):
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (y1 - y0)
    return ([x0, y0, x1, y1], [cx - w * z / 2, cy - h * z / 2, cx + w * z / 2, cy + h * z / 2])

RP = 'Real photograph'
LL = {  # Library of Congress labels (kicker, title, sub)
 'burton_mask_coffin': (RP + ', 1920s', 'The gold mask on the innermost coffin', 'tomb of Tutankhamun'),
 'carter_incision': (RP + ', 1925', 'The examination of the mummy begins', 'Howard Carter leans over the king'),
 'carter_oils': (RP + ', 1925', 'Howard Carter at the gold coffin', 'removing the hardened anointing oils'),
 'throne_couple': (RP, 'Tutankhamun and his queen', 'from the treasures of his tomb'),
 'mask_lc': (RP + ', 1920s', 'The gold mask of Tutankhamun', ''),
 'antechamber_w': (RP + ', 1920s', 'The Antechamber', 'tomb KV62, looking west'),
 'nearing_mummy': (RP + ', 1920s', 'Nearing the mummy', 'Howard Carter at the sarcophagus'),
 'valley_entrance': (RP + ', 1920s', 'Entrance to the Valley of the Kings', ''),
 'passage': (RP + ', 1920s', 'The passage to the Antechamber', 'tomb KV62'),
 'objects_ante1': (RP + ', 1920s', 'Objects in the Antechamber', 'as they were found'), 'objects_ante2': ('', '', ''), 'objects_ante3': ('', '', ''),
 'second_coffin': (RP, 'The second coffin', ''), 'gold_coffin': (RP, 'The innermost coffin', 'solid gold'),
 'canopic_canopy': (RP, 'The canopic shrine', 'in the Treasury'), 'outer_coffin': (RP, 'The outer coffin', 'in the stone sarcophagus'),
 'gold_coffin_head': (RP, 'Head of the gold coffin', ''), 'gold_mask': (RP, 'The gold mask', ''),
 'canopic_chest': (RP, 'The canopic chest', 'alabaster'), 'canopic_lids': (RP, 'Lids of the four canopic jars', ''),
 'viscera_coffin': (RP, 'A miniature gold coffin', 'for the king\'s internal organs'),
 'guardian1': (RP, 'A guardian statue', 'from the tomb of Tutankhamun'), 'guardian2': ('', '', ''),
 'sceptres': (RP, 'The king\'s sceptres', ''), 'walking_stick': (RP, 'One of the king\'s walking sticks', 'bound captives form the handle'),
 'gold_stick': (RP, 'The king\'s gold stick', ''), 'fan': (RP, 'The king\'s fan', ''), 'painted_casket': (RP, 'The painted chest', 'from the Antechamber'),
 'anubis': (RP, 'Anubis guarding the Treasury', ''), 'harpooning': (RP, 'The king harpooning', 'gilded figure from the tomb'),
 'throne': (RP, 'The golden throne', ''), 'throne_back': (RP, 'The back of the golden throne', 'the queen and the king'),
 'valley_kings': (RP, 'The Valley of the Kings', ''), 'tomb_entrance': (RP + ', 1920s', 'Entrance to the tomb', 'KV62'),
 'tut_tomb_tent': (RP + ', 1920s', 'Tutankhamun\'s tomb', 'in the Valley of the Kings'),
 'valley_1': (RP + ', 19th century', 'The Valley of the Kings', 'Thebes'), 'valley_2': ('', '', ''),
 'aerial_valley': (RP + ', aerial view', 'The Valley of the Kings', ''), 'aerial_valley2': ('', '', ''),
 'carnarvon': (RP, 'Lord Carnarvon', ''), 'carter1': (RP + ', 1924', 'Howard Carter', ''),
 'karnak_hall': (RP, 'Karnak, the great hall', 'Thebes'), 'karnak_hall2': ('', '', ''),
 'abydos_ancestors': (RP + ', 1904', 'Seti I and his son honour their ancestors', 'Abydos, the king list'),
 'abydos_tablet': (RP, 'The Abydos King List', 'temple of Seti I'),
 'mummies_museum': (RP + ', about 1900', 'Mummies on display', 'Egyptian Museum'), 'coffins_cairo': (RP, 'Coffins in the Cairo Museum', ''),
 'seti_tomb': (RP, 'Inside the tomb of Seti I', 'one of the great royal tombs'), 'colossi': (RP + ', 19th century', 'The Colossi of Memnon', 'statues of Amenhotep III'),
}
ML = {  # Met labels where the museum title needs shortening
 'hat_seated': ('Real object', 'Seated statue of Hatshepsut', 'The Met, New York'), 'hat_sphinx': ('Real object', 'Sphinx of Hatshepsut', 'reassembled from fragments'),
 'thut1_mother': ('Facsimile painting, 1925', 'Thutmose I and his mother Seniseneb', 'copy of a scene at Deir el-Bahari'),
 'tiye_marriage_scarab': ('Real object', 'The king\'s marriage to Queen Tiye', 'names her parents, Yuya and Thuya'),
 'tiye_face': ('Real object', 'Probably Queen Tiye', 'face from a statue'), 'amarna_letter1': ('Real object', 'An Amarna letter', 'from the king of Assyria to Egypt'),
 'amun_tut': ('Real object', 'The god Amun', 'with the face of Tutankhamun'), 'tut_head': ('Real object', 'Tutankhamun', 'head from a statue'),
 'emb_kerchief': ('Real object', 'Linen from Tutankhamun\'s embalming', 'found near his tomb'), 'deir_sargent': ('Painting, 1890–91', 'Cliffs at Deir el-Bahari', 'John Singer Sargent'),
 'valley_1857': (RP + ', 1857', 'The Valley of the Kings', ''), 'census_letter': ('Real object', 'A letter on papyrus, in Greek', 'Roman Egypt, 3rd century AD'),
 'ptol_queen_head': ('Real object', 'A Ptolemaic queen', '270–250 BC'), 'ptol_queen_statue': ('Real object', 'A Ptolemaic queen, perhaps Cleopatra', ''),
 'ptolemy2_coin': ('Real object', 'Coin of Ptolemy II', ''), 'akh_head': ('Real object', 'Akhenaten', ''), 'nef_relief': ('Real object', 'Queen Nefertiti', 'relief'),
 'princess_head': ('Real object', 'A daughter of Akhenaten', 'head from a statue'), 'aten_talatat': ('Real object', 'Offerings to the Aten', 'temple relief'),
 'yuya_shabti': ('Real object', 'Figure of Yuya', 'from his tomb'), 'yuya_sandals': ('Real object', 'Sandals from the tomb of Yuya and Thuya', ''),
 'amen1_relief': ('Real object', 'Amenhotep I', 'relief'), 'ahmose_nef_cowroid': ('Real object', 'Seal naming Queen Ahmose-Nefertari', ''),
 'thut3_sphinx': ('Real object', 'Thutmose III', 'as a sphinx'), 'isis_horus': ('Real object', 'Isis nursing Horus', ''), 'osiris': ('Real object', 'Osiris', ''),
 'hittite_goddess': ('Real object', 'Hittite gold figure', '14th–13th century BC'), 'chariot_tablet': ('Real object', 'A king in his chariot', 'reign of Thutmose IV'),
 'walking_stick': ('Real object', 'An Egyptian walking stick', ''), 'tut_ring_mold': ('Real object', 'Mould with the name of Tutankhamun', ''),
}
PL_ = {'px_mask_front': 'The gold mask of Tutankhamun', 'px_kv62_chamber': 'The burial chamber of Tutankhamun', 'px_valley_visitors': 'The Valley of the Kings',
       'px_deir_wide': 'The temple of Hatshepsut, Deir el-Bahari', 'px_colossi': 'The Colossi of Memnon', 'px_hattusa_gate': 'The Lion Gate, Hattusa',
       'px_cairo_museum': 'The Egyptian Museum, Cairo', 'px_karnak_cols': 'Karnak', 'px_luxor_night': 'Luxor temple', 'px_ct': 'A CT scanner',
       'px_valley_road': 'The road to the Valley of the Kings', 'px_deir_statues': 'Statues of Hatshepsut at her temple'}

def resolve(key):
    pre, k = key.split(':', 1)
    if pre == 'L':
        c = LOCC[k]; return f'photos/loc_{k}.jpg', LL.get(k, (RP, c['title'][:60], '')), 'Library of Congress'
    if pre == 'M':
        c = METC[k]; lab = ML.get(k, ('Real object', (c['title'] or '')[:58], (c['date'] or '')[:40])); return f'photos/met_{k}.jpg', lab, 'The Met, Open Access'
    if pre == 'P':
        c = PXC['px_' + k]; return f'photos/px_{k}.jpg', ('Today', PL_.get('px_' + k, ''), ''), f"Photo: {c['photographer']} / Pexels"
    if pre == 'I':
        return f'photos/ia_{k}.jpg', ('Plate, 1907', 'The chair of Princess Sitamun', 'from the tomb of Yuya and Thuya'), 'T. M. Davis, The Tomb of Iouiya and Touiyou, 1907'
    raise KeyError(key)

STEREO = {'L:abydos_tablet', 'L:abydos_ancestors', 'L:mummies_museum', 'L:coffins_cairo', 'L:seti_tomb'}
B = lambda t, s='': {'big': t, 'bigsub': s}
Q = lambda t: {'quote': t}
PLAN = [
 # ---------------- cold open
 (0, 'P:mask_front', C(0.12, 0.18, 0.88, 0.72)), (1, 'P:mask_close', IN), (2, 'P:mask_side', C(0.1, 0.15, 0.9, 0.6)),
 (3, 'L:burton_mask_coffin', IN), (4, 'V:c25_cane_walk'),
 (5, 'L:carter_incision', IN, 1, B('CLUBFOOT', 'the left foot, turned inward')), (6, 'L:carter_incision', C(0.2, 0.3, 0.8, 0.9), 1, B('DYING BONE', 'in the same foot')),
 (7, 'V:c27_mosquito', IN, 1, B('MALARIA', 'the deadliest form')), (8, 'L:outer_coffin', IN, 1, B('BROKEN', 'the left thigh bone')),
 (9, 'L:walking_stick', IN, 1, B('~130', 'walking sticks in his tomb')), (9, 'L:gold_stick', IN, 1),
 (10, 'G:two_coffins'), (11, 'L:anubis', IN), (12, 'L:anubis', C(0.3, 0.1, 0.9, 0.6)),
 (13, 'M:tut_head', C(0.15, 0.05, 0.85, 0.6)), (14, 'G:tree_tut_full'),
 (15, 'V:c44_dna_lab'), (16, 'V:c45_bone_drill'), (17, 'G:tree_tut'),
 (18, 'G:scale_4'), (19, 'G:scale_4', None, 1), (19, 'G:scale_charles', None, 1), (21, 'P:mask_side', C(0.1, 0.3, 0.9, 0.8), 1, B('200 YEARS', 'of Habsburg weddings to get there')),
 (22, 'P:mask_front', C(0.1, 0.3, 0.9, 0.9), 1, B('25%', 'Tutankhamun · in a single generation')),
 (23, 'P:karnak_cols', IN), (24, 'V:c13_harem_garden'), (25, 'L:burton_mask_coffin', C(0.2, 0.05, 0.8, 0.55)),
 (26, 'G:card_title'), (27, 'G:tree_tut_full'), (28, 'G:tree_ahmose'), (29, 'L:carter_incision', C(0.0, 0.1, 0.6, 0.7)),
 # ---------------- 1 wonderful things
 (30, 'MAP:valley'), (31, 'L:aerial_valley', IN, 1), (31, 'V:c02_workmen_1922', IN, 1), (32, 'L:carnarvon', IN), (33, 'V:c01_valley_dawn'),
 (34, 'V:c03_step_reveal'), (35, 'L:tomb_entrance', IN), (37, 'L:passage', IN),
 (38, 'L:carter1', IN), (39, 'L:tut_tomb_tent', IN),
 (40, 'L:passage', C(0.3, 0.2, 0.8, 0.8)), (41, 'V:c40_dust_motes'), (42, 'V:c04_candle_hole'),
 (44, 'L:antechamber_w', IN), (45, 'L:objects_ante1', IN), (46, 'L:objects_ante2', IN), (47, 'L:objects_ante3', IN), (48, 'L:painted_casket', IN),
 (49, 'L:guardian1', IN), (50, 'V:c05_antechamber_glint', IN, 1, B('5,000+', 'objects in the tomb')), (51, 'L:valley_kings', IN),
 (52, 'L:carnarvon', C(0.2, 0.0, 0.8, 0.5)), (53, 'V:c27_mosquito'), (54, 'V:c06_cairo_night'),
 (57, 'L:carnarvon', OUT, 1, B('APRIL 1923', 'Lord Carnarvon dies in Cairo')), (58, 'V:c07_press'),
 (59, 'P:cairo_hall', IN, 1, B('2002', 'a study of the people who were there')), (59, 'L:nearing_mummy', IN, 1),
 (60, 'L:carter_oils', IN), (61, 'P:mask_cairo', C(0.1, 0.2, 0.9, 0.7)), (62, 'L:carnarvon', C(0.1, 0.1, 0.7, 0.6), 1, B('A MOSQUITO', 'remember it')),
 # ---------------- 2 the autopsy
 (64, 'L:valley_2', IN), (65, 'L:nearing_mummy', C(0.2, 0.1, 0.8, 0.7)), (66, 'L:outer_coffin', PL), (67, 'V:c09_lab1925'),
 (68, 'L:second_coffin', IN), (69, 'L:gold_coffin', IN), (70, 'L:gold_coffin_head', IN), (71, 'L:gold_coffin', C(0.2, 0.0, 0.8, 0.5), 1, B('110 KG', 'of solid gold · over $10 million today')),
 (72, 'L:carter_oils', C(0.3, 0.2, 0.9, 0.8)), (73, 'V:c08_resin'), (74, 'L:carter_oils', C(0.0, 0.3, 0.6, 0.9)), (75, 'L:gold_coffin_head', C(0.2, 0.3, 0.8, 0.9)),
 (76, 'L:burton_mask_coffin', C(0.25, 0.0, 0.75, 0.4)), (77, 'M:emb_linen', IN), (79, 'V:c10_tools'),
 (80, 'L:gold_mask', IN, 1, B('NOTHING', 'comes loose')), (81, 'L:carter_incision', IN), (82, 'L:carter_incision', C(0.3, 0.2, 0.9, 0.8)),
 (83, 'M:emb_kerchief', IN), (84, 'M:emb_kerchief2', IN), (85, 'L:outer_coffin', C(0.1, 0.2, 0.7, 0.8)), (86, 'L:nearing_mummy', C(0.0, 0.2, 0.6, 0.9)),
 (87, 'L:mask_lc', IN, 1, B('1968', 'a team from Liverpool X-rays the mummy')), (88, 'L:carter_incision', C(0.1, 0.0, 0.7, 0.5), 1, B('NO BREASTBONE')),
 (89, 'L:gold_coffin', C(0.2, 0.4, 0.8, 1.0), 1, B('NO FRONT RIBS')), (90, 'L:mask_lc', C(0.2, 0.0, 0.8, 0.5)),
 (91, 'V:c47_tomb_light', IN, 1), (91, 'L:gold_mask', C(0.2, 0.0, 0.8, 0.6), 1, B('MURDER?', 'a blow to the back of the head')),
 (92, 'L:gold_mask', OUT, 1, B('THE FRAGMENTS', 'remember them')),
 (94, 'L:valley_1', C(0.0, 0.3, 0.7, 0.9)), (95, 'P:karnak_avenue', IN), (96, 'M:ahmose_nef_cowroid', IN),
 # ---------------- 3 the gods married their sisters
 (97, 'P:karnak_cols2', IN), (98, 'M:amun_tut', IN), (99, 'P:cartouches', IN), (100, 'P:luxor_night', IN),
 (101, 'M:isis_horus', IN), (102, 'M:osiris', IN), (103, 'M:isis_horus', C(0.2, 0.0, 0.8, 0.55)), (104, 'P:karnak_cols', C(0.0, 0.4, 1.0, 1.0)),
 (105, 'V:c12_ahmose_army', IN, 1), (105, 'L:karnak_hall', IN, 1), (105, 'P:deir_cliffs', IN, 1), (106, 'L:karnak_hall2', IN), (107, 'V:c11_nile_dawn'),
 (108, 'M:ahmose_nef_cowroid', C(0.2, 0.2, 0.8, 0.8)), (109, 'M:ahmose_nef_jar', IN), (110, 'G:tree_ahmose'),
 (111, 'G:keys_1'), (113, 'P:dna', IN), (115, 'G:keys_1'), (117, 'G:keys_2'), (119, 'G:keys_3'), (121, 'P:dna', C(0.4, 0.3, 1.0, 0.9), 1, B('NO BACKUP')),
 (122, 'G:scale_1'), (124, 'G:scale_2'), (125, 'G:scale_3'), (126, 'G:scale_4'), (127, 'G:scale_red'),
 # ---------------- 4 the harem that saved the dynasty
 (130, 'G:tree_ahmose'), (131, 'M:amen1_relief', IN),
 (132, 'M:amen1_deified', IN), (133, 'M:amen1_relief', C(0.2, 0.1, 0.8, 0.7)), (134, 'V:c28_ct_scan'), (135, 'M:amen1_deified', C(0.2, 0.0, 0.8, 0.5), 1, B('~35', 'his age at death')),
 (137, 'M:amen1_relief', OUT), (138, 'L:karnak_hall', C(0.3, 0.2, 0.9, 0.8)), (139, 'M:amen1_deified', OUT, 1, B('NO SON', 'to succeed him')),
 (140, 'M:thut1_scarab', IN), (141, 'M:thut1_mother', IN), (142, 'M:thut1_mother', C(0.4, 0.1, 1.0, 0.7)),
 (143, 'G:thut_a'), (145, 'G:thut_b'), (148, 'M:hat_seated', IN), (149, 'G:thut_b'),
 (151, 'G:thut_c'), (153, 'M:thut3_sphinx', C(0.4, 0.0, 1.0, 0.6)), (154, 'M:thut3_relief', IN), (155, 'M:thut3_sphinx', IN), (156, 'V:c15_thutmose_march'), (157, 'M:thut3_relief', C(0.3, 0.1, 0.9, 0.6), 1, B('17', 'campaigns into Syria')),
 (158, 'M:hat_seated', C(0.2, 0.0, 0.8, 0.5)), (159, 'M:hat_kneel', IN), (160, 'M:hat_sphinx', IN), (161, 'M:hat_sphinx_head', IN), (162, 'M:hat_large_seated', IN),
 (163, 'P:deir_wide', IN, 1), (163, 'P:deir_statues', IN, 1), (164, 'P:deir_sunset', IN),
 (165, 'M:hat_osiride', IN), (166, 'M:hat_devotional', IN), (167, 'V:c14_smash_statues'),
 (168, 'M:hat_sphinx2', IN, 1), (168, 'V:c35_chisel_cartouche', IN, 1), (169, 'M:hat_osiride2', IN), (170, 'M:hat_seated', OUT),
 (171, 'P:deir_cliffs', C(0.2, 0.2, 0.8, 0.8)), (172, 'M:hat_kneel', C(0.2, 0.0, 0.8, 0.5)), (173, 'M:hat_sphinx', C(0.1, 0.0, 0.6, 0.6), 1, B('ERASED')), (174, 'M:hat_devotional', C(0.2, 0.0, 0.8, 0.5)),
 (175, 'M:thut3_sphinx', C(0.0, 0.0, 0.6, 0.7)), (176, 'M:thut3_relief', OUT), (177, 'L:karnak_hall2', C(0.2, 0.2, 0.8, 0.8)), (178, 'M:amen3_shabti', IN),
 (179, 'V:c13_harem_garden'), (180, 'P:luxor_night', C(0.2, 0.2, 0.8, 0.8), 1), (180, 'M:amen3_shabti', C(0.2, 0.0, 0.8, 0.5), 1),
 (181, 'P:colossi2', IN), (182, 'P:karnak_cols', C(0.0, 0.0, 1.0, 0.5)), (183, 'P:colossi', IN),
 # ---------------- 5 the king who married a commoner
 (184, 'L:colossi', IN), (185, 'P:colossi', C(0.0, 0.2, 0.6, 0.9)), (186, 'V:c16_tribute'),
 (188, 'V:c17_tablet', IN, 1), (188, 'M:amarna_letter1', IN, 1),
 (189, 'M:tiye_face', IN), (190, 'M:tiye_scarab', IN), (191, 'M:tiye_ring', IN), (192, 'M:tiye_marriage_scarab', IN),
 (193, 'M:yuya_shabti', IN), (194, 'M:yuya_sandals', IN), (195, 'M:yuya_jar', IN),
 (196, 'M:tiye_marriage_scarab', C(0.1, 0.1, 0.7, 0.7), 1, B('FRESH BLOOD')), (197, 'G:am3'), (199, 'M:amen3_shabti', OUT), (200, 'M:tiye_ring', C(0.2, 0.2, 0.8, 0.8)), (201, 'M:tiye_scarab', C(0.2, 0.2, 0.8, 0.8), 1, B('GREAT ROYAL WIFE', 'the title given to Sitamun')),
 (202, 'M:amen3_shabti', C(0.2, 0.3, 0.8, 0.9)), (203, 'I:sitamun_chair', IN), (204, 'I:sitamun_chair_back', IN),
 (205, 'M:tiye_face', C(0.15, 0.1, 0.85, 0.6)), (206, 'M:akh_head', IN), (207, 'M:princess_head', IN),
 (208, 'M:tiye_face', OUT), (209, 'V:c05_antechamber_glint'), (210, 'G:nested_coffins', None, 1, B('A LOCK OF HAIR', 'in the smallest one')),
 (211, 'M:tiye_scarab', OUT), (212, 'M:tiye_face', C(0.25, 0.25, 0.75, 0.75)),
 # ---------------- 6 the heretic
 (213, 'M:akh_head', C(0.1, 0.1, 0.9, 0.7)), (214, 'M:akh_shabti', IN), (215, 'M:akh_figure', IN),
 (216, 'P:karnak_cols2', C(0.0, 0.3, 1.0, 0.9)), (217, 'M:aten_talatat', IN), (218, 'M:aten_cartouche', IN), (219, 'V:c19_chisel_amun'),
 (220, 'M:akh_duck', IN), (221, 'MAP:amarna'), (224, 'V:test_amarna'),
 (226, 'M:akh_figure', C(0.2, 0.0, 0.8, 0.5)), (227, 'M:akh_head', OUT), (228, 'M:akh_shabti', C(0.2, 0.0, 0.8, 0.5)),
 (229, 'M:akh_figure', C(0.2, 0.3, 0.8, 0.8), 1, B('A NARROW CHEST')), (230, 'M:akh_duck', C(0.3, 0.1, 0.9, 0.7), 1, B('A SWOLLEN BELLY')), (231, 'M:akh_figure', OUT, 1, B('WIDE HIPS')),
 (232, 'M:aten_table', IN), (233, 'M:aten_talatat', C(0.0, 0.0, 0.6, 0.7), 1, B('MARFAN SYNDROME?')), (234, 'M:aten_cartouche', OUT, 1, B('A HORMONE DISORDER?')),
 (235, 'M:akh_shabti', OUT, 1, B('AN INHERITED DEFORMITY?')), (236, 'G:am3_kids'),
 (237, 'M:akh_head', C(0.25, 0.15, 0.75, 0.65), 1, B('2010', 'the mummies are tested')), (238, 'M:akh_figure', C(0.3, 0.0, 0.7, 0.4), 1, B('NO SIGN', 'of any of those diseases')),
 (239, 'G:am3_kids'), (240, 'M:tut_head', IN),
 (241, 'M:akh_duck', OUT), (242, 'M:aten_talatat', OUT, 1), (242, 'V:c18_aten_rays', IN, 1),
 (243, 'M:aten_table', C(0.2, 0.2, 0.8, 0.8)), (244, 'M:aten_cartouche', C(0.2, 0.2, 0.8, 0.8)), (245, 'P:karnak_cols2', OUT, 1, B('ONE LIKE', 'no temples need to be closed')),
 (247, 'M:nef_relief', IN), (248, 'M:nef_wig', IN), (249, 'M:daughters_relief', IN), (250, 'M:princess_head', C(0.2, 0.1, 0.8, 0.7)),
 (251, 'M:nef_relief2', IN, 1, B('NO SON')), (252, 'G:am3_kids'), (253, 'M:nef_relief', C(0.3, 0.1, 0.9, 0.7)),
 # ---------------- 7 the woman with no name
 (254, 'L:mummies_museum', IN), (255, 'L:coffins_cairo', IN), (256, 'MAP:west_bank'),
 (259, 'V:c21_shaft_rope'), (260, 'L:mummies_museum', C(0.3, 0.2, 0.9, 0.8)), (261, 'L:coffins_cairo', C(0.0, 0.1, 0.6, 0.7), 1, B('AHMOSE')),
 (262, 'M:ahmose_nef_jar', C(0.2, 0.1, 0.8, 0.7)), (263, 'M:thut3_sphinx', OUT), (264, 'L:coffins_cairo', OUT, 1, B('RAMESSES II')),
 (265, 'L:valley_kings', C(0.2, 0.2, 0.8, 0.8)), (266, 'V:c22_side_room'),
 (269, 'G:card_elder'), (270, 'L:mummies_museum', C(0.5, 0.0, 1.0, 0.6)), (271, 'M:tiye_face', C(0.0, 0.0, 0.7, 0.7)), (272, 'M:tiye_marriage_scarab', OUT), (273, 'M:tiye_ring', OUT, 1, B('IT MATCHED')),
 (274, 'V:c45_bone_drill'), (275, 'G:am3'),
 (276, 'G:card_younger'), (278, 'G:am3_kids'), (280, 'L:coffins_cairo', C(0.5, 0.4, 1.0, 1.0)), (281, 'L:valley_2', C(0.2, 0.2, 0.8, 0.8)), (282, 'L:aerial_valley2', IN), (283, 'L:valley_1', OUT, 1, B('TOMB 55')),
 (284, 'G:card_kv55'), (286, 'M:aten_cartouche', C(0.0, 0.0, 0.6, 0.6)),
 (287, 'G:am3_kids'), (288, 'M:akh_head', C(0.0, 0.0, 0.6, 0.6), 1, B('ABOUT 20?')), (289, 'M:akh_shabti', C(0.2, 0.4, 0.8, 1.0), 1, B('30s OR 40s?')),
 (290, 'M:akh_figure', C(0.0, 0.0, 0.6, 0.6), 1, B('AKHENATEN', 'or Smenkhkare?')),
 (291, 'V:c44_dna_lab'), (292, 'G:am3_kids'), (294, 'M:akh_head', C(0.3, 0.3, 0.9, 0.9)), (296, 'G:tut'), (297, 'M:tiye_face', C(0.5, 0.0, 1.0, 0.6)), (298, 'G:tut'), (299, 'G:scale_red'), (301, 'G:tut'),
 (303, 'L:coffins_cairo', C(0.3, 0.3, 0.9, 0.9)), (304, 'L:mummies_museum', C(0.0, 0.3, 0.6, 0.9)), (305, 'G:card_younger'), (306, 'P:cairo_museum', IN), (307, 'P:cairo_hall', C(0.2, 0.2, 0.8, 0.8)),
 (308, 'P:cairo_museum', C(0.2, 0.3, 0.8, 0.9), 1, B('APRIL 2021', '22 royal mummies move across Cairo')), (308, 'L:mummies_museum', OUT, 1),
 (309, 'P:cairo_hall', OUT), (310, 'P:kv62_chamber', IN), (311, 'P:valley_visitors', IN),
 # ---------------- 8 the boy king
 (312, 'M:princess_head', OUT), (313, 'M:aten_talatat', C(0.3, 0.2, 0.9, 0.8), 1, B('TUTANKHATEN', '"living image of the Aten"')),
 (314, 'V:c23_boy_throne'), (315, 'L:throne', IN), (316, 'M:amun_tut', C(0.2, 0.1, 0.8, 0.7)), (317, 'V:c24_amarna_empty'), (318, 'M:tut_ring_mold', IN),
 (319, 'M:amun_tut', OUT, 1, B('TUTANKHAMUN', '"living image of Amun"')), (319, 'M:tut_head', OUT, 1),
 (320, 'L:throne_couple', IN), (321, 'L:throne_back', C(0.0, 0.1, 0.6, 0.8)), (322, 'M:nef_relief2', C(0.2, 0.1, 0.8, 0.7)),
 (323, 'G:tut_ank'), (326, 'L:throne_back', IN), (327, 'L:throne_back', C(0.4, 0.1, 1.0, 0.8)), (328, 'L:throne_couple', C(0.2, 0.1, 0.8, 0.7)),
 (329, 'M:tut_head', C(0.2, 0.0, 0.8, 0.5)), (331, 'V:c25_cane_walk', IN, 1, B('CLUBFOOT', 'the left foot')),
 (332, 'L:gold_stick', IN, 1, B('KÖHLER DISEASE II', 'two bones of the foot dying')), (333, 'V:c28_ct_scan'), (335, 'L:gold_stick', C(0.2, 0.0, 0.8, 0.5)), (336, 'P:kv62_chamber', C(0.0, 0.2, 0.6, 0.9)),
 (337, 'L:walking_stick', IN), (338, 'L:gold_stick', OUT, 1, B('~130', 'walking sticks and staffs')), (339, 'L:sceptres', IN), (340, 'L:gold_stick', C(0.2, 0.5, 0.8, 1.0)),
 (341, 'L:walking_stick', C(0.4, 0.0, 1.0, 0.8), 1), (341, 'L:walking_stick', C(0.0, 0.2, 0.6, 1.0), 1), (342, 'M:walking_stick', IN),
 (343, 'L:sceptres', C(0.3, 0.1, 0.9, 0.7)), (344, 'L:fan', IN), (345, 'L:harpooning', IN), (346, 'V:c26_archer_seated'),
 (347, 'M:tut_head', OUT), (348, 'P:dna', IN, 1, B('PLASMODIUM', 'falciparum')), (349, 'P:dna', C(0.3, 0.2, 0.9, 0.8), 1, B('MALARIA TROPICA')),
 (350, 'L:carnarvon', C(0.3, 0.0, 0.9, 0.6)), (351, 'V:c27_mosquito'),
 (353, 'G:am3'), (354, 'M:yuya_shabti', C(0.2, 0.0, 0.8, 0.5)), (355, 'V:c11_nile_dawn'), (356, 'M:tut_head', C(0.25, 0.25, 0.75, 0.75)),
 (357, 'G:tut_ank'), (358, 'M:tut_ring_mold', OUT), (359, 'L:gold_stick', C(0.2, 0.2, 0.8, 0.7)), (360, 'G:tut', None, 1), (360, 'L:mask_lc', OUT, 1),
 # ---------------- 9 the two daughters
 (361, 'L:anubis', OUT), (362, 'L:canopic_canopy', IN), (363, 'G:two_coffins'), (366, 'G:two_coffins', None, 1, B('5–6 MONTHS')), (367, 'G:two_coffins', None, 1, B('FULL TERM', 'or near it')),
 (368, 'G:tut_dt'), (371, 'L:valley_kings', OUT), (372, 'L:throne_couple', OUT), (373, 'L:throne_back', OUT),
 (374, 'G:tut_dt'), (376, 'G:tut'), (378, 'L:anubis', C(0.0, 0.3, 0.6, 0.9)), (379, 'L:canopic_chest', IN), (380, 'L:gold_mask', C(0.2, 0.2, 0.8, 0.8)),
 # ---------------- 10 how did he die
 (381, 'L:mask_lc', C(0.15, 0.1, 0.85, 0.6)), (382, 'L:gold_coffin_head', OUT), (383, 'L:carter_incision', C(0.4, 0.0, 1.0, 0.6)), (384, 'L:guardian1', C(0.2, 0.0, 0.8, 0.5)),
 (385, 'L:guardian2', IN, 1, B('A BLOW TO THE HEAD?')), (386, 'L:gold_mask', C(0.1, 0.0, 0.9, 0.5)),
 (387, 'P:ct', IN, 1, B('2005', 'the mummy is CT-scanned')), (388, 'P:ct', C(0.3, 0.2, 0.9, 0.8), 1, B('1,700', 'images')), (389, 'L:mask_lc', OUT, 1), (389, 'L:carter_incision', OUT, 1),
 (390, 'L:gold_coffin_head', C(0.2, 0.0, 0.8, 0.5), 1, B('NO BLOW', 'to the head')),
 (391, 'P:ct', OUT), (392, 'L:outer_coffin', C(0.3, 0.3, 0.9, 0.9), 1, B('A BROKEN THIGH BONE', 'just above the knee')), (393, 'L:nearing_mummy', OUT, 1), (393, 'L:gold_coffin', OUT, 1),
 (394, 'L:carter_oils', OUT), (395, 'L:objects_ante3', C(0.0, 0.2, 0.6, 0.9)), (396, 'V:c29_chariot'), (397, 'M:chariot_tablet', IN),
 (398, 'M:tut_head', C(0.0, 0.0, 0.7, 0.7)), (399, 'M:amun_tut', C(0.25, 0.25, 0.75, 0.75)), (400, 'L:gold_stick', C(0.0, 0.0, 0.6, 0.6), 1, B('CLUBFOOT + DYING BONE')),
 (401, 'M:emb_kerchief_blue', IN, 1, B('MALARIA')), (402, 'L:outer_coffin', OUT, 1, B('A BROKEN LEG?')),
 (403, 'M:tut_necklace', IN, 1, B('SICKLE-CELL?')), (404, 'M:tut_necklace', C(0.3, 0.2, 0.7, 0.8)),
 (405, 'L:mask_lc', C(0.3, 0.3, 0.7, 0.8)), (406, 'P:mask_close2', IN, 1, B('~19', 'his age at death · around 1323 BC')), (407, 'L:valley_kings', C(0.0, 0.0, 0.6, 0.6)), (408, 'L:throne_couple', C(0.5, 0.0, 1.0, 0.7)),
 # ---------------- 11 a funeral in a hurry
 (409, 'L:tomb_entrance', C(0.2, 0.2, 0.8, 0.8)), (410, 'L:passage', OUT), (411, 'P:kv62_chamber', C(0.2, 0.1, 0.8, 0.7)), (412, 'P:kv62_chamber', OUT, 1, B('FOUR', 'small rooms')),
 (413, 'L:seti_tomb', IN, 1), (413, 'P:valley_road', IN, 1), (414, 'L:valley_1', OUT), (415, 'L:tut_tomb_tent', C(0.2, 0.2, 0.8, 0.8)),
 (416, 'P:kv62_chamber', C(0.5, 0.0, 1.0, 0.6)), (417, 'P:kv62_chamber', C(0.6, 0.1, 0.95, 0.5)), (418, 'V:c47_tomb_light'),
 (419, 'L:passage', C(0.0, 0.0, 0.6, 0.6), 1, B('2019', 'Getty Conservation Institute')), (420, 'P:kv62_chamber', C(0.0, 0.0, 0.5, 0.5), 1, B('MICROBES')),
 (421, 'V:c30_painters'), (422, 'P:valley_visitors', OUT), (423, 'V:c31_sealing'),
 (425, 'L:viscera_coffin', IN), (426, 'L:viscera_coffin', C(0.2, 0.0, 0.8, 0.5), 1, B('NEFERNEFERUATEN', 'an older royal name beneath his')), (426, 'L:canopic_chest', OUT, 1), (426, 'L:canopic_lids', IN, 1),
 (427, 'L:guardian2', C(0.2, 0.0, 0.8, 0.5)), (428, 'P:mask_3q', C(0.1, 0.15, 0.9, 0.6), 1), (428, 'P:mask_close', C(0.2, 0.2, 0.8, 0.8), 1), (429, 'P:mask_soft', C(0.1, 0.2, 0.9, 0.7), 1, B('DEBATED')),
 (430, 'L:tomb_entrance', OUT), (431, 'L:objects_ante2', C(0.2, 0.2, 0.8, 0.8)), (432, 'L:painted_casket', C(0.2, 0.2, 0.8, 0.8)), (433, 'L:valley_kings', C(0.4, 0.4, 1.0, 1.0)),
 # ---------------- 12 the widow's letter
 (434, 'MAP:hittite'), (437, 'V:c46_queen_letter|M:hittite_goddess'),
 (439, 'V:c17_tablet', IN, 1, Q('"My husband has died."')), (440, 'V:c17_tablet', IN, 1, Q('"A son I have not."')),
 (441, 'M:hittite_goddess', C(0.2, 0.1, 0.8, 0.7), 1, Q('"But to you, they say, the sons are many."')),
 (442, 'P:hattusa_gate', IN, 1, Q('"If you would give me one son of yours, he would become my husband."')),
 (443, 'V:c33_hattusa', IN, 1, Q('"Never shall I pick out a servant of mine and make him my husband."')),
 (444, 'P:hattusa_lion', IN), (445, 'M:hittite_ingot', IN), (446, 'M:hittite_goddess', OUT), (447, 'V:c32_messenger'),
 (448, 'P:hattusa_gate', C(0.0, 0.3, 0.7, 0.9), 1), (448, 'M:hittite_ingot', C(0.2, 0.2, 0.8, 0.8), 1), (449, 'MAP:zannanza'),
 (454, 'L:throne_couple', C(0.0, 0.0, 0.6, 0.7)), (455, 'L:throne_back', C(0.2, 0.2, 0.8, 0.8)), (456, 'M:nef_relief2', OUT), (457, 'V:c34_caravan'),
 (458, 'L:valley_2', OUT, 1, B('AY', 'an old official becomes king')), (459, 'G:card_ring'), (460, 'P:valley_road', C(0.2, 0.2, 0.8, 0.8)), (461, 'L:valley_1', C(0.3, 0.0, 0.9, 0.6), 1, B('NO TOMB', 'that we know of')),
 (463, 'V:c39_corridor_fade'),
 # ---------------- 13 erased
 (464, 'MAP:abydos'), (466, 'G:kings_0'), (467, 'G:kings_1'), (468, 'G:kings_2'), (471, 'L:abydos_tablet', IN),
 (472, 'M:hat_osiride_red', IN), (473, 'M:hat_sphinx', OUT), (474, 'V:c35_chisel_cartouche'),
 (475, 'G:card_kv55'), (476, 'V:c36_sand_tomb'), (477, 'L:abydos_ancestors', IN),
 # ---------------- 14 what if the dna is wrong
 (478, 'P:dna', OUT), (479, 'M:tut_head', C(0.2, 0.2, 0.8, 0.8), 1, B('2010', 'not everyone accepts the results')),
 (480, 'P:dna', C(0.0, 0.0, 0.6, 0.6), 1), (480, 'L:carter_oils', C(0.3, 0.0, 0.9, 0.6), 1), (480, 'M:emb_linen', C(0.0, 0.0, 0.6, 1.0), 1),
 (481, 'P:cairo_hall', C(0.0, 0.0, 0.6, 0.6), 1, B('MARC GABOLDE', 'French Egyptologist')), (482, 'G:cousins', None, 2), (482, 'G:tut_full', None, 1),
 (483, 'G:tut'), (484, 'M:nef_relief', OUT), (485, 'G:tut_full'), (486, 'G:cousins'), (487, 'G:tut_full'),
 # ---------------- 15 why didn't they stop
 (488, 'G:tut_dt'), (489, 'G:two_coffins'), (490, 'M:princess_head', C(0.3, 0.3, 0.8, 0.8)), (491, 'M:isis_horus', OUT, 1, B('WHY?')),
 (494, 'M:osiris', C(0.2, 0.0, 0.8, 0.5)), (495, 'M:amun_tut', C(0.0, 0.3, 0.6, 0.9)), (496, 'V:c13_harem_garden'), (497, 'L:anubis', C(0.3, 0.3, 0.9, 0.9)), (498, 'L:canopic_lids', C(0.2, 0.2, 0.8, 0.8)),
 (499, 'M:amun_tut', C(0.2, 0.0, 0.8, 0.5)), (500, 'M:isis_horus', C(0.2, 0.3, 0.8, 0.9)),
 (501, 'V:c37_alexandria'), (503, 'M:ptolemy2_coin', IN), (504, 'M:ptol_queen_head', IN), (505, 'M:ptolemy2_coin', C(0.2, 0.2, 0.8, 0.8), 1, B('PHILADELPHOI', '"the sibling-lovers"')),
 (506, 'M:ptol_queen_statue', IN), (507, 'M:census_letter', IN), (508, 'M:census_letter', C(0.0, 0.0, 0.8, 0.5), 1, B('1 IN 6', 'marriages in some towns · by some counts')), (508, 'M:census_letter', C(0.2, 0.5, 1.0, 1.0), 1),
 (509, 'M:isis_horus', C(0.25, 0.1, 0.75, 0.6)),
 # ---------------- close
 (510, 'P:mask_front', IN), (511, 'P:mask_side', OUT), (512, 'P:mask_close2', C(0.2, 0.1, 0.8, 0.6)),
 (515, 'L:carter_incision', OUT), (516, 'V:c25_cane_walk'), (517, 'G:tut_full'), (518, 'G:two_coffins'),
 (519, 'L:abydos_tablet', C(0.3, 0.2, 0.9, 0.8)), (520, 'L:abydos_ancestors', C(0.0, 0.2, 0.6, 0.9)), (521, 'P:mask_cairo', OUT), (522, 'V:c39_corridor_fade'),
]

# Momento re-edit (MOMENTO_SYSTEM.md): physical metaphors, modern parallels, more motion. (sentence, clip, extra, replace?)
A = lambda **k: k
ADD = [
 (6, 'm32_foot_xray', A(ann=[{'k': 'circle', 'c': [0.40, 0.67], 'rad': 0.085, 't': 0.4}])),
 (7, 'm08_blood_cells', {}), (9, 'm05_sticks_row', A(big='~130', bigsub='walking sticks in his tomb', count=True, pos=[0.58, 0.30])),
 (15, 'm12_dna_helix', {}), (17, 'm11_royal_siblings', {}), (18, 'm01_gen_clinic', {}), (27, 'm03_thread_wall', {}),
 (70, 'm04_gold_scale', A(big='110 kg', bigsub='of solid gold', count=True, pos=[0.74, 0.30])), (77, 'm17_coffin_sun', {}, True), (79, 'm16_hot_knife', {}, True),
 (95, 'm14_hourglass', {}), (102, 'm18_isis_wings', {}), (120, 'm07_key_break', {}), (130, 'm09_royal_wedding', {}),
 (153, 'm20_harem_baby', {}), (160, 'm21_woman_crowned', {}, True), (188, 'm23_gold_counting', {}), (199, 'm24_commoner_bride', {}),
 (218, 'm27_temple_shut', {}, True), (232, 'm26_sculptors', {}), (249, 'm48_princesses', {}),
 (291, 'm28_lab_mummy', {}, True), (334, 'm32_foot_xray', {}), (337, 'm05_sticks_row', {}), (349, 'm08_blood_cells', {}),
 (393, 'm36_chariot_crash', {}), (406, 'm15_candle_out', {}), (424, 'm37_rush_tomb', {}), (428, 'm38_goldsmith', {}),
 (445, 'm39_hittite_king', {}, True), (451, 'm40_stopped_caravan', {}), (455, 'm35_old_men', {}), (458, 'm41_old_king', {}),
 (464, 'm42_kinglist_carve', {}), (479, 'm43_dna_screen', {}), (482, 'm01_gen_clinic', {}), (504, 'm44_greek_wedding', {}),
 (508, 'm45_census', {}), (513, 'm38_goldsmith', A(spd=0.5)), (517, 'm09_royal_wedding', A(spd=0.5)),
]

# v3 (direct study of the Momento originals): moving footage first. AI reconstructions (a*) + free Pexels stock (s*, build/stock).
# (sentence, clip, replace-first-shot?)  inserted clips get weight n=2.
ADD3 = [
 (10,'a01_wooden_box',0),(13,'a02_boy_king',0),(19,'a03_habsburg',0),(21,'a04_weddings',1),(32,'a05_carnarvon_desk',0),(37,'a06_steps',0),
 (31,'a72_seventeen_steps',0),(38,'a07_telegram',0),(39,'a08_steamship',1),(40,'a09_chip_hole',0),(43,'a10_two_men_candle',0),(46,'a11_animal_couch',0),
 (57,'a12_sickbed_1923',0),(59,'a13_archive_files',0),(64,'a14_1925_morning',1),(66,'a15_coffin_carry',0),(69,'a73_gold_coffin_lamp',0),(74,'a16_resin_tar',1),
 (77,'a74_heat_lamps',0),(82,'a17_autopsy_table',1),(86,'a18_sand_tray',0),(98,'a19_pharaoh_horus',1),(104,'a20_priests_offer',1),(133,'a21_mummy_garlands',1),
 (139,'a22_empty_throne',0),(140,'a23_general',0),(142,'a24_common_woman',1),(146,'a25_royal_children',0),(155,'a26_chariot_king',1),(157,'a27_army_march',1),
 (159,'a28_queen_regent',0),(177,'a29_royal_nursery',1),(184,'a30_am3_court',0),(187,'a31_syrian_tribute',0),(194,'a32_tomb_1905',0),(205,'a33_tiye_baby',1),
 (206,'a34_young_akhenaten',0),(217,'a35_aten_worship',0),(220,'a36_royal_barge',1),(222,'a37_amarna_build',0),(243,'a38_bow_to_sun',1),(247,'a39_nefertiti',0),
 (256,'a40_robbers',0),(257,'a41_priests_carry',0),(258,'a42_cliff_shaft',0),(260,'a43_cache_coffins',1),(265,'a44_loret_1898',1),(282,'a45_kv55_1907',1),
 (285,'a46_face_ripped',0),(303,'a47_princesses',1),(308,'a48_golden_parade',1),(312,'a49_birth_amarna',1),(315,'a50_whisper_officials',0),(316,'a51_temple_reopen',1),
 (320,'a52_young_couple',0),(336,'a53_stick_grip',1),(361,'a54_treasury',1),(408,'a55_young_widow',1),(413,'a56_great_tomb',0),(419,'a57_conservators',1),
 (426,'a58_rename_coffin',0),(435,'a59_hittite_king',0),(436,'a60_hittite_scribe',0),(452,'a61_ambush',0),(453,'a62_chariot_clash',0),(481,'a63_scholar',1),
 (489,'a64_mourning',0),(494,'a65_healer',1),(502,'a66_ptolemy_court',0),(506,'a67_cleopatra',0),(509,'a68_roman_family',1),(12,'a69_daughters_lamp',1),
 (101,'a70_gods_family',1),(97,'a71_karnak_priest',1),(180,'a75_harem_mothers',0),(185,'a76_gold_nubia',1),(211,'a77_hair_box',1),(218,'a78_akh_temple_close',0),
 (251,'a79_children_play',1),(319,'a80_tut_coronation',0),(345,'a81_boy_bow',0),(352,'a82_mosquito_marsh',0),(379,'a83_embalm_babies',0),(384,'a84_mourners',1),
 (409,'a85_funeral_proc',1),(432,'a86_painters_rush',1),(433,'a87_seal_door',1),(458,'a88_ay_crowned',1),(471,'a89_erase_names',0),(480,'a90_dna_doubt',0),
 (23,'s01_karnak_cols1',1),(182,'s02_karnak_cols2',1),(216,'s03_karnak_cols3',1),(245,'s04_karnak_ruins',1),(106,'s05_karnak_obelisks',1),(99,'s06_karnak_hiero',1),
 (465,'s09_hieroglyphs_wall',0),(355,'s11_nile_aerial1',0),(185,'s13_nile_aerial3',0),(237,'s15_lab_pipette',1),(368,'s16_lab_closeup',0),(387,'s17_ct_doctor',1),
 (391,'s19_xray_show',1),(87,'s19_xray_show',0),(88,'s20_xray_read',1),(90,'s21_xray_doctors',1),(272,'s22_microscope_glove',1),(348,'s23_microscope_lens',1),
 (306,'s27_cairo_rooftop',1),(307,'s28_cairo_skyline',1),(92,'s32_candle',1),(380,'s33_candle_dark',1),(519,'s34_candles_out',0),(117,'s35_key_door',0),
 (121,'s36_locked_door',1),(71,'s37_gold_bars',1),(350,'s38_mosquito_bite',1),(63,'s39_mosquito2',0),(420,'s40_bacteria',1),(417,'s41_microbes',0),
 (60,'s42_old_photos',1),(114,'s44_family_photos',0),(113,'s45_dna_helix',1),(478,'s46_dna_dark',1),(476,'s47_sand_timelapse',0),(254,'s50_mummy_museum',1),
 (521,'s51_tourists_landmark',0),
]

ADD4 = [
 (426,'b01_canopic_coffinettes',1),
 (360,'b02_king_foot',1),
 (196,'b03_am3_tiye_walk',1),
 (22,'b04_king_profile',1),
 (269,'b05_three_bodies',0),
 (341,'b06_captive_stick',1),
 (477,'b07_sand_kinglist',1),
 (427,'b08_rework_workshop',1),
 (143,'b09_thut1_family',0),
 (311,'b10_glass_case',1),
 (323,'b11_young_rites',0),
 (459,'b12_ring_1930s',0),
 (111,'b13_corridor_door',0),
 (292,'b14_dna_screen',0),
 (363,'b15_two_tiny_coffins',0),
 (65,'b16_lid_lift',1),
 (178,'b17_minor_wife',1),
 (486,'b18_many_weddings',0),
 (163,'b19_hatshepsut_temple',1),
 (119,'b20_newborn_hand',0),
 (448,'b21_queen_dictates',1),
 (354,'b22_bone_sample',1),
 (115,'b23_two_keys',0),
 (201,'b24_tiye_honoured',1),
 (255,'b25_cliff_procession',1),
 (415,'b26_noble_tomb',1),
 (189,'b27_choose_tiye',0),
 (313,'b28_present_sun',1),
 (507,'b29_roman_square',1),
 (183,'b30_king_balcony',1),
 (506,'b31_ptolemaic_queen',1),
 (131,'b32_prince_bath',1),
 (135,'b33_mummy_mask',1),
 (290,'b34_king_behind',1),
 (505,'b35_sibling_thrones',1),
 (414,'b36_hasty_tomb',1),
 (282,'b37_kv55_1907',1),
 (356,'b38_feverish_king',1),
 (394,'b39_rough_work',1),
 (207,'b40_princess_shadow',1),
 (162,'b41_hatshepsut_beard',0),
 (171,'b42_thut3_masons',1),
 (500,'b43_isis_osiris',1),
 (211,'b44_hair_coffin',1),
 (444,'b45_queen_letter_night',1),
 (214,'b46_new_name_carved',1),
 (499,'b47_king_as_god',1),
 (51,'b48_sealed_rubble',1),
 (192,'b49_yuya_thuya',0),
 (442,'b50_hittite_messenger',1),
 (503,'b51_ptolemy_temple',1),
 (213,'b52_coronation_a4',1),
 (495,'b53_grieving_parents',1),
 (253,'b54_hidden_woman',1),
 (96,'b55_sister_wedding',1),
 (322,'b56_nef_daughters',1),
 (491,'b57_tiny_coffin_door',1),
 (411,'b58_yellow_chamber',1),
 (200,'b59_sitamun_dais',0),
 (446,'b60_hittite_astonished',1),
 (256,'r_robbers',0),
 (257,'r_priests_carry',0),
 (185,'r_gold_nubia',0),
 (452,'r_ambush',0),
 (352,'r_mosquito_swarm',0),
 (205,'r_tiye_baby',1),
 (319,'r_tut_coronation',0),
 (78,'r_heat_lamps',0),
]

GFXN = {'am3': 'tree_am3', 'am3_kids': 'tree_am3_kids', 'tut': 'tree_tut', 'tut_ank': 'tree_tut_ank', 'tut_dt': 'tree_tut_dt', 'tut_full': 'tree_tut_full',
        'thut_a': 'tree_thut_a', 'thut_b': 'tree_thut_b', 'thut_c': 'tree_thut_c'}

def main():
    shots, seen, used = [], set(), {}
    VAR = [(0.0, 0.0, 0.62, 0.62), (0.38, 0.38, 1.0, 1.0), (0.38, 0.0, 1.0, 0.62), (0.0, 0.38, 0.62, 1.0), (0.15, 0.25, 0.75, 0.85)]
    for row in PLAN:
        s, key = row[0], row[1]; mv = row[2] if len(row) > 2 and row[2] else IN; n = row[3] if len(row) > 3 else 1; extra = row[4] if len(row) > 4 else {}
        if '|' in key:
            a, fb = key.split('|'); key = a if os.path.exists(os.path.join(ROOT, 'build', 'clips', a[2:] + '.mp4')) else fb
        pre, k = key.split(':', 1)
        if pre == 'V':
            shots.append(dict({'s': s, 'clip': f'build/clips/{k}.mp4', 'n': n}, **extra)); continue
        if pre == 'MAP':
            shots.append({'s': s, 'clip': f'build/maps/{k}.mp4', 'n': n}); continue
        if pre == 'G':
            shots.append(dict({'s': s, 'img': f'build/gfx/{GFXN.get(k, k)}.png', 'gfx': True, 'n': n}, **extra)); continue
        path, lab, credit = resolve(key)
        sig = (path, tuple(mv[0]), tuple(mv[1]))
        if sig in used: q = VAR[used[sig] % len(VAR)]; used[sig] += 1; mv = C(*q)
        else: used[sig] = 0
        sh = {'s': s, 'img': path, 'a': mv[0], 'b': mv[1], 'n': n, 'credit': credit}
        if pre == 'I': sh['pr'] = True
        if key in STEREO: sh['crop'] = [0.05, 0.08, 0.5, 0.93]
        if key not in seen and not extra.get('big') and not extra.get('quote') and any(lab): sh.update(kick=lab[0], title=lab[1], sub=lab[2]); seen.add(key)
        sh.update(extra); shots.append(sh)
    rows = list(ADD) + [(a, b, {'n': 3} if not r else {}, bool(r)) for a, b, r in ADD3 + ADD4]
    for row in rows:
        sn, k, ex = row[0], row[1], row[2]; rep = len(row) > 3 and row[3]
        d = 'stock' if os.path.exists(os.path.join(ROOT, 'build', 'stock', k + '.mp4')) else 'clips'
        if not os.path.exists(os.path.join(ROOT, 'build', d, k + '.mp4')): continue
        sh = dict({'s': sn, 'clip': f'build/{d}/{k}.mp4', 'n': 1}, **ex)
        idx = [i for i, x in enumerate(shots) if x['s'] == sn]
        if rep and idx: shots[idx[0]] = sh; continue
        if idx:
            shots.insert(idx[-1] + 1, sh)
            for i in idx: shots[i]['n'] = shots[i].get('n', 1) or 1
        else:
            j = next((i for i, x in enumerate(shots) if x['s'] > sn), len(shots)); shots.insert(j, sh)
    json.dump(shots, open(os.path.join(ROOT, 'shots.json'), 'w'), indent=0)
    print(len(shots), 'shots;', len({x.get('img') or x.get('clip') for x in shots}), 'sources')

if __name__ == '__main__': main()
