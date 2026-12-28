"""Shot plan for the Pompeii POV film -> shots.json (read by film.py).

PLAN rows: (sentence, key[, move[, n]]). A key is an image in IMG, "clip:<map>" (build/maps/<map>.mp4), or
"C:<name>|<fallback key>" for a Wikimedia Commons photo in photos/commons/<name>.jpg (the fallback is used while it
is not downloaded yet). Several rows for one sentence split its time by n. The first time an image appears it
carries its label and credit; later uses carry only the credit.
"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = 'build/images/museum/'
MET = 'The Met, Open Access'
AIC = 'Art Institute of Chicago, CC0'
IMG = {  # key: (path, kicker, title, sub, credit)
 'casts': (M + 'pp_photos/met299472.jpg', 'Real photograph, about 1875', 'Plaster casts of victims', 'Pompeii, photographed by Giorgio Sommer', MET),
 'street': (M + 'pp_photos/met629811.jpg', 'Real photograph, about 1853', 'A street in Pompeii', 'by Firmin-Eugène Le Dien', MET),
 'vesmerg': (M + 'pp_photos/met286574.jpg', 'Real photograph, about 1855', 'Vesuvius from Naples', 'by Giacomo Caneva', MET),
 'ruinswc': (M + 'pp_photos/met893901.jpg', 'Watercolour, 1853', 'Ruins at Pompeii', 'Gabriel-Auguste Ancelet', MET),
 'tepid': (M + 'pp_photos/met363330.jpg', 'Watercolour, 1829', 'The baths of Pompeii', 'the tepidarium, by Robert Wetten', MET),
 'hercgate': (M + 'pp_photos/met459659.jpg', 'Etching, 1778', 'The Herculaneum Gate, Pompeii', 'Giovanni Battista Piranesi', MET),
 'isis': (M + 'pp_photos/met390202.jpg', 'Engraving, about 1781', 'The Temple of Isis, Pompeii', '', MET),
 'triclin': (M + 'pp_photos/met334337.jpg', 'Watercolour, about 1824', 'A Pompeian dining room', 'House of Actaeon', MET),
 'bay_gouache': (M + 'pp_photos/met460707.jpg', 'Painting, about 1835', 'The Bay of Naples', '', MET),
 'renoir': (M + 'pp_photos/met437427.jpg', 'Painting, 1881', 'The Bay of Naples', 'Auguste Renoir', MET),
 'smoulder': (M + 'pp_photos/met341667.jpg', 'Painting, 1871', 'A land of smouldering fire', 'Alfred William Hunt', MET),
 'catel': (M + 'pp_photos/met395504.jpg', 'Painting, about 1821', 'The Bay of Naples and Vesuvius', 'Franz Ludwig Catel', MET),
 'erupt_night': (M + 'pp_photos/met461568.jpg', 'Painting, 19th century', 'Vesuvius erupting at night', 'Naples souvenir sketchbook', MET),
 'erupt_paint': (M + 'pp_eruption/met438159.jpg', 'Painting, 1824', 'An eruption of Vesuvius', 'Johan Christian Dahl', MET),
 'ves_drawing': (M + 'pp_eruption/met16073.jpg', 'Drawing, 1904', 'Vesuvius', 'Mary Newbold Sargent', MET),
 'erupt1779': (M + 'pp_eruption/met631849.jpg', 'Print, 1779', 'Vesuvius erupting, 8 August 1779', 'Louis Boily', MET),
 'ves1757': (M + 'pp_eruption/met812174.jpg', 'Print, 1762', 'Vesuvius as it was in 1757', '', MET),
 'cubiculum': (M + 'pp_eruption/met247017.jpg', 'Real Roman bedroom', 'From a villa at Boscoreale', 'near Pompeii, buried in AD 79', MET),
 'titus_plate': (M + 'pp_eruption/met762332.jpg', 'Print, about 1588', 'The emperor Titus', 'Adriaen Collaert', MET),
 'naples_sm': (M + 'pp_eruption/met461529.jpg', 'Painting, about 1820', 'Naples and Vesuvius', 'from San Martino', MET),
 'pliny_doves': (M + 'pp_eruption/met206913.jpg', 'Mosaic, 1783', '"The Doves of Pliny"', 'after an ancient mosaic Pliny described', MET),
 'frH1': (M + 'pp_fresco/met247010.jpg', 'Real Roman fresco', 'Villa at Boscoreale', 'near Pompeii, buried in AD 79', MET),
 'frH2': (M + 'pp_fresco/met247011.jpg', 'Real Roman fresco', 'Villa at Boscoreale', 'buried in AD 79', MET),
 'frH3': (M + 'pp_fresco/met247009.jpg', 'Real Roman fresco', 'A woman with a kithara', 'villa at Boscoreale, buried in AD 79', MET),
 'frF1': (M + 'pp_fresco/met247016.jpg', 'Real Roman fresco', 'Painted wall, Boscoreale', 'buried in AD 79', MET),
 'frF2': (M + 'pp_fresco/met247015.jpg', '', '', '', MET),
 'frF3': (M + 'pp_fresco/met247014.jpg', '', '', '', MET),
 'frL': (M + 'pp_fresco/met247008.jpg', 'Real Roman fresco', 'Garlands, Boscoreale', 'buried in AD 79', MET),
 'peri': (M + 'pp_fresco/met247005.jpg', 'Real Roman fresco', 'From a villa courtyard', 'Boscoreale', MET),
 'black1': (M + 'pp_fresco/met250939.jpg', 'Real Roman fresco', 'The "black room", Boscotrecase', 'villa buried in AD 79', MET),
 'black2': (M + 'pp_fresco/met250940.jpg', '', '', '', MET),
 'eng_interior': (M + 'pp_mood/met408024.jpg', 'Engraving, 1804', 'Inside the excavated city', 'Francesco Piranesi', MET),
 'eng_street1': (M + 'pp_photos/met408026.jpg', 'Engraving, 1804', 'Entering Pompeii', 'Francesco Piranesi', MET),
 'eng_street2': (M + 'pp_photos/met408046.jpg', 'Engraving, 1804', 'A row of shops', 'Francesco Piranesi', MET),
 'plan': (M + 'pp_mood/met408020.jpg', 'Engraving, 1804', 'Plan of the excavations', 'Francesco Piranesi', MET),
 'galley': (M + 'pp_mood/met342210.jpg', 'Drawing, 16th century', 'A Roman galley', '', MET),
 'lamp': (M + 'pp_objects/met246270.jpg', 'Real object', 'Roman oil lamp', '1st century AD', MET),
 'titus_coin': (M + 'pp_objects/met246878.jpg', 'Real coin, minted AD 79', 'Gold coin of Titus', '', MET),
 'titus_sest': (M + 'pp_objects/met248039.jpg', 'Real coin', 'Bronze coin of Titus', 'AD 80–81', MET),
 'vesp_coin': (M + 'pp_objects/met246877.jpg', 'Real coin', 'Gold coin of Vespasian', 'AD 77–78', MET),
 'stylus': (M + 'pp_objects/met252501.jpg', 'Real objects', 'Roman inkwell and stylus', '1st–2nd century AD', MET),
 'stylus2': (M + 'pp_objects/met252502.jpg', '', '', '', MET),
 'scalpel': (M + 'pp_objects/met244206.jpg', 'Real Roman instruments', 'A scalpel', '1st–2nd century AD, for comparison', MET),
 'forceps': (M + 'pp_objects/met244314.jpg', '', 'Forceps', '', MET),
 'probe': (M + 'pp_objects/met250623.jpg', '', 'A probe', '', MET),
 'key': (M + 'pp_objects/met244238.jpg', 'Real object', 'Roman key', '1st century AD', MET),
 'amphora': (M + 'pp_objects/met254781.jpg', 'Real object', 'Roman wine amphora', '', MET),
 'pines': (M + 'pp_photos/met287956.jpg', 'Real photograph, 19th century', 'Italian stone pines', 'the "umbrella pine"', MET),
 'naples_card': (M + 'pp_eruption/met727750.jpg', '', '', '', MET),
 'volaire': ('build/images/aic/volaire.jpg', 'Painting, 1771', 'The eruption of Vesuvius', 'Pierre-Jacques Volaire', AIC),
 'sommer2': ('build/images/aic/sommer_cast.jpg', 'Real photograph, 1880', 'Plaster cast of a victim', 'Pompeii, by Giorgio Sommer', AIC),
 'kilburn': ('build/images/aic/kilburn.jpg', 'Real photograph, 1891', 'Excavations at Pompeii', 'B. W. Kilburn', AIC),
 'flight': ('build/images/aic/flight.jpg', 'Sculpture, 1873', 'Flight from Pompeii', 'Giovanni Maria Benzoni', AIC),
 'spout': ('build/images/aic/spout.jpg', 'Real object from Pompeii', 'A fountain spout', '1st century AD', AIC),
 'bradstreet': ('build/images/aic/bradstreet.jpg', 'Print, early 19th century', 'Vesuvius erupting at night', 'Robert Bradstreet', AIC),
 'vonalt': ('build/images/aic/vonalt.jpg', 'Watercolour, 1835', 'Naples with Vesuvius', 'Rudolf von Alt', AIC),
 'court': ('build/images/aic/pompeian_court.jpg', '19th-century reconstruction', 'Inside a Pompeian house', 'the Pompeian Court, London, about 1854', AIC),
 'lamp1c': ('build/images/aic/lamp1c.jpg', 'Real object', 'Roman bronze lamp', 'mid-1st century AD', AIC),
}
COMMONS = json.load(open(os.path.join(ROOT, 'photos', 'commons', 'meta.json'))) if os.path.exists(os.path.join(ROOT, 'photos', 'commons', 'meta.json')) else {}

IN, OUT = ([0.04, 0.04, 0.96, 0.96], [0.14, 0.12, 0.86, 0.88]), ([0.14, 0.12, 0.86, 0.88], [0.03, 0.03, 0.97, 0.97])
PL, PR = ([0.0, 0.08, 0.72, 0.92], [0.28, 0.08, 1.0, 0.92]), ([0.28, 0.08, 1.0, 0.92], [0.0, 0.08, 0.72, 0.92])
def C(x0, y0, x1, y1, z=0.9):   # a detail crop with a slow push in
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0), (y1 - y0)
    return ([x0, y0, x1, y1], [cx - w * z / 2, cy - h * z / 2, cx + w * z / 2, cy + h * z / 2])

PLAN = [
 # cold open
 (0, 'street', IN), (1, 'clip:bay'), (2, 'eng_street2', PL), (3, 'court', IN), (4, 'ruinswc', C(0.1, 0.1, 0.8, 0.8)),
 (5, 'renoir', PL), (6, 'vesmerg', IN), (7, 'ves_drawing', OUT), (8, 'volaire', IN, 1, {'big': '18 HOURS', 'bigsub': 'until almost everyone who stays is dead'}), (8, 'casts', C(0.1, 0.2, 0.9, 0.8), 1),
 (9, 'street', C(0.3, 0.2, 0.9, 0.8)), (10, 'casts', IN), (11, 'casts', C(0.05, 0.15, 0.55, 0.6)),
 # 1 the last ordinary morning
 (12, 'eng_street1', IN), (13, 'C:street|street', PR, 1), (13, 'street', C(0.2, 0.45, 0.8, 0.95), 1), (14, 'C:graffiti|frF1', IN), (15, 'frF2', IN),
 (16, 'eng_street2', C(0.0, 0.2, 0.6, 0.9)), (17, 'lamp1c', IN), (18, 'ruinswc', C(0.2, 0.3, 0.8, 0.9), 1, {'big': '81 LOAVES', 'bigsub': 'found carbonized in the oven of Modestus'}),
 (19, 'clip:amph'), (20, 'court', C(0.0, 0.2, 0.6, 0.9), 1, {'big': 'AD 59', 'bigsub': 'a riot at the gladiator games'}), (20, 'spout', OUT, 1), (21, 'volaire', C(0.0, 0.5, 0.5, 1.0)), (22, 'eng_interior', C(0.3, 0.2, 0.8, 0.8), 1, {'big': '10 YEARS', 'bigsub': 'games banned at Pompeii by the Senate'}), (23, 'frH1', IN),
 (24, 'court', C(0.3, 0.2, 0.9, 0.8)), (25, 'smoulder', IN), (26, 'spout', IN), (27, 'frH1', C(0.0, 0.0, 0.6, 0.6)), (28, 'ves_drawing', PR),
 (29, 'eng_interior', PL, 1), (29, 'ruinswc', C(0.4, 0.1, 1.0, 0.7), 1), (30, 'clip:misenum'), (32, 'stylus', IN),
 # 2 the warning nobody understood
 (33, 'ruinswc', OUT), (34, 'kilburn', C(0.05, 0.1, 0.5, 0.9)), (35, 'hercgate', C(0.1, 0.1, 0.7, 0.8)), (36, 'isis', C(0.3, 0.2, 0.8, 0.7)),
 (37, 'catel', C(0.0, 0.3, 0.6, 0.9), 1, {'big': '600 SHEEP', 'bigsub': 'dead near Pompeii, according to Seneca'}), (38, 'eng_interior', OUT, 1), (38, 'triclin', C(0.2, 0.2, 0.8, 0.8), 1),
 (39, 'triclin', IN), (40, 'frF1', C(0.1, 0.1, 0.9, 0.6), 1), (40, 'frF3', IN, 1), (41, 'vesmerg', PL), (42, 'catel', IN), (43, 'renoir', C(0.3, 0.0, 0.9, 0.6)),
 (44, 'C:crater|ves_drawing', IN, 1), (44, 'ves1757', C(0.2, 0.1, 0.8, 0.6), 1), (45, 'naples_sm', PR), (46, 'street', C(0.0, 0.2, 0.6, 0.9)),
 # 3 the cloud shaped like a tree
 (47, 'erupt1779', IN), (48, 'erupt1779', C(0.25, 0.0, 0.85, 0.6)), (49, 'pines', IN, 1), (49, 'pines', C(0.2, 0.0, 0.8, 0.5), 1),
 (50, 'erupt_night', C(0.3, 0.0, 0.9, 0.7)), (51, 'erupt1779', C(0.3, 0.0, 0.7, 0.4)), (52, 'erupt_paint', C(0.1, 0.0, 0.6, 0.5)),
 (53, 'volaire', C(0.3, 0.0, 0.9, 0.6)), (54, 'erupt_night', C(0.5, 0.1, 1.0, 0.7)), (55, 'erupt1779', OUT), (56, 'erupt_paint', C(0.2, 0.3, 0.8, 0.9)),
 # 4 the stones that fell like hail
 (57, 'erupt_paint', C(0.4, 0.1, 1.0, 0.6)), (58, 'bradstreet', IN), (59, 'eng_street1', C(0.2, 0.0, 0.8, 0.5)), (60, 'street', C(0.1, 0.5, 0.7, 1.0)),
 (61, 'frH3', C(0.3, 0.05, 0.7, 0.45)), (62, 'smoulder', OUT, 1), (62, 'smoulder', C(0.0, 0.0, 0.6, 0.6), 1), (63, 'street', C(0.4, 0.1, 1.0, 0.7)),
 (64, 'hercgate', IN), (65, 'eng_street1', OUT), (66, 'vesp_coin', IN, 1), (66, 'lamp', IN, 1), (66, 'key', IN, 1), (67, 'clip:roads'),
 (68, 'triclin', C(0.2, 0.3, 0.8, 0.9)), (69, 'frH2', C(0.0, 0.0, 0.7, 0.7)), (70, 'cubiculum', IN), (71, 'volaire', PR), (72, 'street', OUT),
 (73, 'tepid', C(0.0, 0.0, 0.6, 0.6)), (74, 'casts', C(0.4, 0.3, 1.0, 0.9), 1), (74, 'casts', C(0.0, 0.0, 0.6, 0.6), 1), (75, 'erupt_night', IN),
 # 5 the admiral sails into the cloud
 (76, 'pliny_doves', IN), (77, 'pliny_doves', C(0.2, 0.2, 0.8, 0.8)), (78, 'stylus', IN, 1, {'big': '37 BOOKS', 'bigsub': 'the Natural History of Pliny the Elder'}), (78, 'stylus2', IN, 1), (79, 'lamp1c', C(0.2, 0.2, 0.8, 0.8)),
 (80, 'tepid', PR), (81, 'black1', IN), (82, 'erupt_paint', OUT), (83, 'stylus', C(0.2, 0.2, 0.8, 0.8)), (84, 'galley', IN), (85, 'stylus2', C(0.2, 0.3, 0.8, 0.7)),
 (86, 'catel', C(0.4, 0.1, 1.0, 0.7)), (87, 'bay_gouache', PL), (88, 'frH3', C(0.25, 0.1, 0.75, 0.55)), (89, 'galley', C(0.2, 0.1, 0.8, 0.7)), (90, 'clip:voyage'),
 (91, 'erupt_night', C(0.0, 0.2, 0.6, 0.9)), (92, 'erupt1779', C(0.4, 0.2, 1.0, 0.8)), (93, 'smoulder', C(0.3, 0.3, 1.0, 0.9)), (94, 'galley', OUT),
 (95, 'erupt_paint', IN), (96, 'galley', PR), (97, 'clip:stabiae'), (98, 'frF3', IN),
 # 6 the admiral who fell asleep
 (99, 'triclin', OUT), (100, 'tepid', C(0.3, 0.3, 0.9, 0.9)), (101, 'triclin', C(0.0, 0.2, 0.6, 0.8)), (102, 'erupt_night', OUT), (103, 'erupt_paint', C(0.0, 0.4, 0.6, 1.0)),
 (104, 'cubiculum', C(0.1, 0.2, 0.9, 1.0)), (105, 'cubiculum', C(0.3, 0.3, 0.8, 0.8)), (106, 'frL', IN), (107, 'peri', IN), (108, 'cubiculum', C(0.35, 0.1, 0.65, 0.6)),
 (109, 'frH1', C(0.3, 0.2, 1.0, 0.9)), (110, 'hercgate', OUT), (111, 'erupt1779', IN), (112, 'erupt_paint', C(0.2, 0.2, 0.8, 0.8)), (113, 'black1', C(0.2, 0.2, 0.8, 0.8)),
 (114, 'renoir', OUT), (115, 'black2', IN),
 # 7 midnight at Herculaneum
 (116, 'clip:hercmap'), (118, 'bradstreet', C(0.0, 0.3, 0.7, 1.0), 1), (118, 'bay_gouache', C(0.0, 0.4, 0.6, 1.0), 1), (119, 'bay_gouache', C(0.0, 0.3, 0.6, 0.9)),
 (120, 'erupt_paint', C(0.3, 0.0, 0.9, 0.6)), (121, 'erupt_night', IN, 1), (121, 'erupt_paint', PL, 1), (122, 'volaire', C(0.0, 0.3, 0.6, 0.9)),
 (123, 'kilburn', IN, 1, {'big': '≈ 300', 'bigsub': 'skeletons found on the ancient beach of Herculaneum'}), (123, 'kilburn', C(0.5, 0.1, 1.0, 0.8), 1), (124, 'flight', C(0.2, 0.0, 0.8, 0.6)), (125, 'flight', C(0.3, 0.3, 0.8, 0.8)),
 (126, 'lamp1c', IN), (127, 'sommer2', C(0.5, 0.2, 1.0, 0.8)), (128, 'bradstreet', OUT), (130, 'casts', IN),
 (131, 'cubiculum', IN), (132, 'black1', IN, 1, {'big': 'HUNDREDS', 'bigsub': 'of papyrus scrolls, turned to charcoal'}), (132, 'black2', C(0.2, 0.2, 0.8, 0.8), 1), (133, 'stylus', OUT),
 (134, 'black1', C(0.1, 0.1, 0.6, 0.6), 1), (134, 'stylus2', IN, 1), (134, 'black2', IN, 1, {'big': 'ON VICES', 'bigsub': 'Philodemus - title read in 2025'}), (135, 'black1', OUT),
 # 8 dawn
 (136, 'bay_gouache', IN), (137, 'street', PR), (138, 'catel', PL), (139, 'erupt_night', OUT, 1), (139, 'volaire', C(0.4, 0.0, 1.0, 0.6), 1), (140, 'flight', IN),
 (141, 'clip:capri'), (142, 'black2', C(0.2, 0.2, 0.8, 0.8)), (143, 'lamp', OUT), (144, 'flight', C(0.1, 0.0, 0.9, 0.7), 1), (144, 'frH2', C(0.4, 0.3, 1.0, 0.9), 1),
 (145, 'frH3', C(0.3, 0.1, 0.7, 0.5)), (146, 'isis', IN), (147, 'erupt_paint', C(0.0, 0.0, 0.5, 0.5)), (148, 'street', C(0.2, 0.0, 0.8, 0.6)),
 (149, 'erupt_night', C(0.2, 0.3, 0.8, 0.9)), (150, 'casts', C(0.0, 0.3, 0.6, 0.9)), (151, 'smoulder', PR), (152, 'erupt_paint', IN), (153, 'casts', C(0.3, 0.0, 0.9, 0.5)),
 (154, 'bay_gouache', OUT, 1), (154, 'cubiculum', OUT, 1),
 # 9 the ones who got out
 (155, 'hercgate', C(0.3, 0.2, 0.9, 0.8)), (156, 'titus_coin', IN), (157, 'titus_plate', IN, 1), (157, 'titus_sest', IN, 1), (157, 'titus_coin', C(0.2, 0.2, 0.8, 0.8), 1),
 (158, 'eng_street1', PR), (159, 'stylus2', OUT), (160, 'clip:survivors'), (161, 'key', OUT), (162, 'frH2', C(0.3, 0.1, 1.0, 0.8)), (163, 'ruinswc', IN),
 # 10 the town that disappeared
 (164, 'plan', IN), (165, 'eng_interior', OUT), (166, 'ves1757', IN), (167, 'renoir', PR), (168, 'hercgate', PL), (169, 'eng_street1', IN), (170, 'plan', C(0.2, 0.2, 0.8, 0.8)),
 # 11 the hollows in the ash
 (171, 'casts', IN), (172, 'casts', C(0.1, 0.1, 0.7, 0.7)), (173, 'kilburn', C(0.0, 0.0, 0.5, 1.0)), (174, 'sommer2', IN), (175, 'casts', C(0.0, 0.1, 0.55, 0.6)),
 (176, 'casts', C(0.45, 0.3, 1.0, 0.9)), (177, 'sommer2', C(0.5, 0.2, 1.0, 0.8)), (178, 'sommer2', C(0.1, 0.2, 0.7, 0.9)), (179, 'casts', C(0.3, 0.4, 0.9, 1.0)),
 (180, 'casts', IN, 1, {'big': '13', 'bigsub': 'people in the Garden of the Fugitives'}), (180, 'casts', C(0.0, 0.2, 0.6, 0.9), 1), (180, 'sommer2', OUT, 1), (181, 'casts', OUT),
 (182, 'scalpel', IN, 1), (182, 'forceps', IN, 1), (183, 'probe', IN), (184, 'kilburn', IN), (185, 'casts', C(0.1, 0.1, 0.7, 0.7), 1, {'big': '2020', 'bigsub': 'two new casts, at Civita Giuliana'}), (185, 'sommer2', OUT, 1),
 (186, 'casts', C(0.0, 0.2, 0.6, 0.9)), (187, 'casts', C(0.4, 0.2, 1.0, 0.9)), (188, 'sommer2', C(0.3, 0.2, 0.9, 0.8)), (189, 'casts', OUT),
 (190, 'casts', C(0.2, 0.2, 0.8, 0.8)), (191, 'casts', PL, 1, {'big': '1,000+', 'bigsub': 'victims found so far at Pompeii'}), (192, 'plan', OUT), (193, 'ves_drawing', IN),
 # 12 what the DNA said
 (194, 'flight', IN), (195, 'casts', C(0.0, 0.0, 0.6, 0.6)), (196, 'flight', C(0.3, 0.0, 0.8, 0.5)), (197, 'casts', C(0.1, 0.2, 0.9, 0.9), 1, {'big': 'DNA', 'bigsub': 'from 14 casts - published 2024'}), (197, 'sommer2', IN, 1),
 (198, 'casts', C(0.0, 0.0, 0.6, 0.6), 1, {'big': 'A MAN', 'bigsub': 'the adult wearing the gold bracelet'}), (199, 'casts', C(0.4, 0.3, 1.0, 0.9), 1, {'big': 'NOT RELATED', 'bigsub': 'to the child'}), (200, 'frH3', C(0.2, 0.0, 0.9, 0.6)), (201, 'frH2', IN), (202, 'vesp_coin', IN),
 (203, 'casts', OUT, 1), (203, 'sommer2', OUT, 1), (204, 'flight', OUT), (205, 'sommer2', C(0.1, 0.1, 0.7, 0.7)), (206, 'casts', IN),
 # 13 the day we still don't know
 (207, 'erupt1779', PR), (208, 'stylus', IN, 1, {'big': '24 AUGUST', 'bigsub': 'in the manuscripts of Pliny’s letter'}), (209, 'frF1', IN, 1), (209, 'frF1', C(0.2, 0.2, 0.8, 0.8), 1, {'big': 'XVI K NOV', 'bigsub': '17 October - charcoal writing found in 2018'}), (210, 'renoir', IN),
 (211, 'stylus2', C(0.1, 0.3, 0.9, 0.7)), (212, 'street', IN), (213, 'erupt_paint', OUT),
 # close
 (214, 'street', IN), (215, 'hercgate', PR, 1), (215, 'eng_street1', OUT, 1), (216, 'naples_sm', IN), (217, 'casts', C(0.2, 0.2, 0.8, 0.8)), (218, 'erupt1779', IN),
 (219, 'bradstreet', IN, 1, {'big': 'MARCH 1944', 'bigsub': 'the last eruption of Vesuvius'}), (220, 'ves1757', IN), (221, 'erupt_night', C(0.2, 0.2, 0.8, 0.8), 1, {'big': 'DOZENS', 'bigsub': 'of American B-25 bombers wrecked'}), (222, 'vonalt', PL), (223, 'vesmerg', IN),
 (224, 'clip:redzone'), (226, 'sommer2', C(0.2, 0.2, 0.8, 0.8), 1, {'big': '18 HOURS', 'bigsub': 'the people of Pompeii'}), (227, 'casts', OUT, 1), (227, 'vesmerg', OUT, 1),
]

def main():
    shots, seen, used = [], set(), {}
    VAR = [(0.0, 0.0, 0.62, 0.62), (0.38, 0.38, 1.0, 1.0), (0.38, 0.0, 1.0, 0.62), (0.0, 0.38, 0.62, 1.0), (0.15, 0.25, 0.75, 0.85)]
    for row in PLAN:
        s, key = row[0], row[1]; mv = row[2] if len(row) > 2 else IN; n = row[3] if len(row) > 3 else 1
        extra = row[4] if len(row) > 4 else {}
        if key.startswith('clip:'):
            shots.append({'s': s, 'clip': f"build/maps/{key[5:]}.mp4", 'n': n}); continue
        extra = row[4] if len(row) > 4 else {}
        lab = None
        if key.startswith('C:'):
            name, fb = key[2:].split('|'); p = f'photos/commons/{name}.jpg'
            if os.path.exists(os.path.join(ROOT, p)) and name in COMMONS:
                m = COMMONS[name]; path, lab = p, (m.get('kick', ''), m.get('title', ''), m.get('sub', ''), m['credit']); key = 'C:' + name
            else: key = fb
        if lab is None: path, *lab = IMG[key]
        sig = (path, tuple(mv[0]), tuple(mv[1]))
        if sig in used:                       # the same image with the same framing again: reframe on another region
            q = VAR[used[sig] % len(VAR)]; used[sig] += 1; mv = C(*q)
        else: used[sig] = 0
        sh = {'s': s, 'img': path, 'a': mv[0], 'b': mv[1], 'n': n, 'credit': lab[3]}
        if key not in seen and not extra.get('big'): sh.update(kick=lab[0], title=lab[1], sub=lab[2]); seen.add(key)
        sh.update(extra); shots.append(sh)
    json.dump(shots, open(os.path.join(ROOT, 'shots.json'), 'w'), indent=0)
    print(len(shots), 'shots;', len({x.get('img') for x in shots}), 'images')

if __name__ == '__main__': main()
