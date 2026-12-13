PLAN = {}
PLAN['00_cold_open'] = [
 ["C t_lights ; stamp=ISTANBUL|NOVEMBER 2026"],
 ["P p_dome_int", "G t_cellar ; at=a team of workers"],
 ["P p_hs_ext", "P p_nave ; at=It has been a cathedral", "D 0.25,0.15,0.75,0.65 ; at=It has survived"],
 ["P p_hs_dusk", "G t_corridor ; at=About what lies beneath it"],
 ["G t_arch", "C h_priest_wall ; at=A priest who walked"],
 ["G t_mud", "D 0.30,0.20,0.85,0.80 ; at=archaeologists have reached"],
 ["G t_dark2 ; at=Nine tunnels", "G t_hypogeum ; at=A tomb older", "C t_water ; at=And water"],
 ["G t_sloped", "D 0.30,0.25,0.75,0.75 ; at=One of them"],
 ["D 0.15,0.15,0.65,0.65"],
]
PLAN['01_great_church'] = [
 ["P p_hs_aerial_old ; lt=Hagia Sophia|Aerial photograph, 20th century", "D 0.30,0.20,0.80,0.70 ; at=three churches"],
 ["M m_med ; at=The first was consecrated", "G h_church360b ; at=It was a long hall"],
 ["M m_churches ; at=It burned down"],
 ["P p_hippodrome ; at=Then, in January ; lt=The Hippodrome|Sultanahmet Square, Istanbul", "G h_nika_fire ; at=For days, Constantinople burned", "D 0.20,0.10,0.80,0.70 ; at=The rioters set fire"],
 ["P p_justinian_sv ; lt=Emperor Justinian|Mosaic, San Vitale, Ravenna", "D 0.30,0.05,0.75,0.60 ; at=And only weeks later"],
 ["G h_isidore ; at=He chose two men", "P p_capital ; at=Their task"],
 ["P p_aisle", "D 0.25,0.20,0.75,0.75 ; at=Thousands of workers"],
 ["G h_inaugurationb", "P p_nave2 ; at=For more than five hundred years"],
 ["P p_dome2 ; lt=The dome|Hagia Sophia, Istanbul"],
 ["P p_imperial_gate ; at=But a building this heavy", "G t_cistern_room ; at=on walls and vaults"],
]
PLAN['02_dome_fell'] = [
 ["P p_nave3"],
 ["D 0.20,0.00,0.80,0.50 ; at=It was wide", "D 0.10,0.45,0.70,0.95 ; at=Within twenty years"],
 ["G h_dome_collapse ; at=In five hundred and fifty-three", "D 0.25,0.25,0.75,0.75 ; at=Then, in five hundred and fifty-eight"],
 ["P p_justinian_hs ; lt=Justinian offers the church|Mosaic, southwest entrance, Hagia Sophia"],
 ["D 0.40,0.40,0.95,0.95 ; at=The work was given", "P p_fossati_nave ; at=So he built a new one ; lt=The nave of Hagia Sophia|Lithograph after Gaspare Fossati, 1852"],
 ["P p_hs_old ; at=That is the dome"],
 ["P p_virgin_apse ; at=On Christmas Eve ; lt=Virgin and Child|Apse mosaic, 9th century", "D 0.25,0.05,0.75,0.50 ; at=A court poet"],
 ["P p_walls ; lt=Land walls of Constantinople|Istanbul"],
 ["G h_earthquake ; at=In nine hundred", "P p_ani ; at=an Armenian named Trdat ; lt=Cathedral of Ani|Built by Trdat, 989–1001"],
 ["P p_fossati_ext ; at=In thirteen forty-six"],
 ["P p_hs_west", "D 0.20,0.40,0.80,0.95 ; at=The foundations"],
]
PLAN['03_city_water'] = [
 ["P p_golden_horn"],
 ["P p_valens ; lt=Aqueduct of Valens|Istanbul", "P p_binbirdirek ; at=And beneath the city ; lt=Cistern of Philoxenos|Istanbul"],
 ["P p_cistern ; at=The greatest of them ; lt=Basilica Cistern|Istanbul", "M m_city ; at=one hundred and fifty metres", "M c336 ; at=Three hundred and thirty-six"],
 ["P p_medusa ; lt=Basilica Cistern|Medusa head column base"],
 ["P p_theodosius_cistern"],
 ["G h_gyllius_floor ; at=Centuries later", "D 0.35,0.35,0.95,0.95 ; at=They drew water"],
 ["D 0.05,0.10,0.65,0.70", "C h_gyllius_boat ; at=He was rowed"],
 ["P p_palace_mosaic ; lt=Mosaic of the Great Palace|6th century, Istanbul"],
 ["D 0.10,0.10,0.70,0.70"],
]
PLAN['04_doge_grave'] = [
 ["P p_const_map ; lt=Constantinople|The Byzantine city", "D 0.55,0.38,1.00,0.72 ; at=It came from other Christians"],
 ["P p_crusaders ; lt=The Crusaders enter Constantinople|Eugène Delacroix, 1840", "D 0.30,0.20,0.85,0.75 ; at=In April"],
 ["G h_crusade_sackb", "D 0.10,0.20,0.60,0.80 ; at=Gold, silver"],
 ["P p_gallery ; at=For more than fifty years"],
 ["D 0.20,0.10,0.80,0.70"],
 ["P p_dandolo_print ; lt=Enrico Dandolo|Doge of Venice, later engraving", "D 0.52,0.05,1.00,0.75 ; at=Yet it was his fleet"],
 ["P p_gallery2 ; at=He died in the city"],
 ["P p_dandolo_slab ; at=Today, visitors"],
 ["D 0.10,0.25,0.90,0.75 ; at=It does not", "P p_omphalion ; at=The original tomb"],
 ["P p_omphalion2"],
]
PLAN['05_legends'] = [
 ["P p_fall_painting ; lt=The Fall of Constantinople|Folk painting, 19th century", "P p_walls2 ; at=Ottoman soldiers"],
 ["G h_1453_crowd", "D 0.20,0.20,0.80,0.80 ; at=An old prophecy"],
 ["C h_doors"],
 ["P p_mehmed ; lt=Sultan Mehmed II|Gentile Bellini, 1480"],
 ["G h_priest_wallb", "C h_priest_wall ; at=As they came for him"],
 ["P p_marble_col"],
 ["P p_capital2"],
 ["P p_topkapi ; at=Passages to the sultans ; lt=Topkapı Palace|Istanbul", "G t_corridor2 ; at=Some people swore"],
 ["P p_minarets3"],
]
PLAN['06_sultans'] = [
 ["P p_minarets"],
 ["P p_minarets2 ; at=Later, minarets", "D 0.05,0.10,0.75,0.80 ; at=until there were four"],
 ["P p_hs_south ; at=But by the reign", "D 0.25,0.30,0.75,0.90 ; at=The walls were leaning"],
 ["P p_sinan_statue ; lt=Mimar Sinan|Statue in Edirne", "P p_buttress ; at=and he strengthened it"],
 ["P p_hs_2017"],
 ["P p_turbe_domes ; lt=Tombs of the sultans|Hagia Sophia", "P p_turbe2 ; at=Then came the tombs", "P p_baptistery_ext ; at=One sultan"],
 ["D 0.20,0.20,0.80,0.80"],
 ["G h_plaster", "P p_deesis ; at=The faces of Christ ; lt=The Deesis|Mosaic, 13th century"],
 ["G h_whittemore", "D 0.30,0.10,0.80,0.70 ; at=Under it"],
 ["P p_hs_fortepan ; lt=Hagia Sophia|Photograph, 1930s", "P p_ataturk ; at=on the orders ; lt=Mustafa Kemal Atatürk"],
 ["P p_comnenus ; lt=Emperor John II Komnenos and Empress Irene|Mosaic, 12th century", "D 0.30,0.10,0.75,0.60 ; at=And behind every surface"],
]
PLAN['07_walls'] = [
 ["P p_gallery3"],
 ["P p_runes ; at=In the stone balustrade ; lt=Norse runes|Gallery balustrade, Hagia Sophia", "D 0.20,0.20,0.80,0.80 ; at=And they appear"],
 ["P p_obelisk_relief ; at=The carving is usually ; lt=Guards of the emperor|Obelisk base, Hippodrome, 4th century", "D 0.10,0.40,0.70,1.00 ; at=one of the Scandinavians", "D 0.20,0.10,0.80,0.70 ; at=Probably bored"],
 ["P p_seraph ; at=High above the floor", "G h_fossati ; at=When the Swiss-Italian"],
 ["P p_seraph2 ; lt=The angel's face|Uncovered in 2009"],
 ["P p_sweating ; lt=The wishing column|Hagia Sophia", "D 0.25,0.25,0.75,0.75 ; at=According to legend"],
 ["G t_arch2"],
 ["G t_water4"],
]
PLAN['08_first_looks'] = [
 ["P p_hs_interior_old ; lt=Hagia Sophia|Photograph, early 20th century", "G h_schneider ; crop=0.0,0.45,1.0,1.0 ; at=began digging"],
 ["P p_theod_ruins ; lt=Remains of the second church|West of Hagia Sophia", "P p_lamb ; at=a long marble frieze"],
 ["P p_theod_ruins2 ; at=But he could not go deeper"],
 ["G h_tomb1946 ; at=Then, in nineteen forty-six"],
 ["D 0.20,0.20,0.80,0.80", "P p_byz_coin ; at=The tomb may have belonged ; lt=Coin of Byzantium|The Greek city before Constantinople"],
 ["P p_dassonville ; at=The tomb was recorded"],
 ["G h_diver ; at=In two thousand and nine"],
 ["D 0.25,0.25,0.75,0.75"],
]
PLAN['09_restoration'] = [
 ["P p_scaffold_dome ; lt=Hagia Sophia|Interior under restoration"],
 ["P p_hs_istanbul", "D 0.25,0.10,0.75,0.60 ; at=Engineers wanted"],
 ["P p_hs_panorama", "G t_cellar2 ; at=And down below"],
 ["D 0.20,0.20,0.80,0.80"],
 ["M m_found ; at=In February"],
 ["G t_dark3 ; at=And that was only"],
]
PLAN['10_mud'] = [
 ["G t_mud2", "D 0.20,0.30,0.75,0.90 ; at=almost to the ceiling"],
 ["G t_mud3", "M c3000 ; at=That is about three thousand tons"],
 ["P p_hs_2007"],
 ["M c420 ; at=Nine tunnels"],
 ["G t_long"],
 ["G t_corridor5"],
 ["G t_survey3", "G t_dark ; at=Many passages continue"],
 ["D 0.30,0.30,0.70,0.70"],
]
PLAN['11_water_beneath'] = [
 ["G t_water_s"],
 ["P p_cistern2 ; at=explained that the tunnel", "G t_sloped2 ; at=It falls at a gentle slope"],
 ["G t_drain"],
 ["G t_mortar", "D 0.30,0.30,0.80,0.80 ; at=It was almost certainly"],
 ["P p_sunset", "D 0.30,0.50,0.80,1.00 ; at=and to keep it"],
 ["P p_imperial_gate2"],
 ["P p_cistern3", "D 0.30,0.20,0.80,0.80 ; at=Where it ends"],
]
PLAN['12_older'] = [
 ["G t_deep"],
 ["D 0.30,0.40,0.70,0.95"],
 ["D 0.10,0.10,0.60,0.60"],
 ["G h_roman_street", "D 0.25,0.45,0.75,0.95 ; at=a Roman street"],
 ["D 0.10,0.40,0.60,0.95 ; at=Officials have said"],
 ["G t_vault", "D 0.20,0.40,0.80,0.95 ; at=And instead of destroying it"],
 ["D 0.20,0.20,0.80,0.80"],
]
PLAN['13_tomb'] = [
 ["G t_hyp2"],
 ["P p_garden_ambo ; lt=The garden beside Hagia Sophia|Istanbul", "G t_hyp3 ; at=It has four rooms"],
 ["G t_hyp4"],
 ["G t_dig_floor"],
 ["D 0.20,0.40,0.80,0.95"],
 ["D 0.30,0.30,0.70,0.70", "G h_byzantium_tomb ; at=Or a family tomb"],
]
PLAN['14_structure_six'] = [
 ["G t_surveyb"],
 ["G t_structure6b"],
 ["D 0.20,0.20,0.80,0.80"],
 ["G t_s6c", "D 0.35,0.20,0.75,0.80 ; at=One of its corridors", "G t_s6b ; at=And it connects"],
 ["G t_s6d"],
 ["D 0.30,0.20,0.80,0.80"],
 ["D 0.30,0.30,0.70,0.70"],
]
PLAN['15_what_they_are'] = [
 ["P p_mihrab"],
 ["D 0.20,0.20,0.80,0.80", "P p_medusa2 ; at=towards the great cistern"],
 ["P p_scaffolding", "D 0.30,0.30,0.70,0.70 ; at=No hidden treasure"],
 ["G t_corridor_end ; at=What the archaeologists", "D 0.00,0.20,0.60,0.80 ; at=Foundations of churches", "D 0.20,0.50,0.80,1.00 ; at=A tomb older"],
 ["G t_lights3"],
 ["P p_sunset2", "D 0.30,0.20,0.80,0.70 ; at=And they are considering"],
]
PLAN['16_ending'] = [
 ["P p_praying"],
 ["P p_hs_entrance_mosaic", "P p_mihrab2 ; at=Sultans prayed here", "D 0.20,0.20,0.80,0.80 ; at=The last Byzantines"],
 ["D 0.10,0.40,0.90,1.00", "C t_water ; at=water ran quietly"],
 ["P p_marble_door", "C t_lights ; at=Somewhere further in"],
 ["P p_hs_night"],
]
