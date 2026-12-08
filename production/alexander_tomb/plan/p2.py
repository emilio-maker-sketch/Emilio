PLAN = {}
PLAN['03_hijack'] = [
 ["G s3_split"],
 ["D 0.0,0.0,0.6,0.7", "D 0.4,0.3,1.0,1.0 ; at=wanted to hold it together", "G s3_ptolemy_egypt ; at=Ptolemy, in Egypt", "D 0.45,0.05,0.95,0.65 ; at=He had taken over the treasury", "D 0.0,0.3,0.7,1.0 ; at=Perdiccas did not trust him"],
 ["D 0.2,0.0,0.9,0.7"],
 ["M ptolemy_march"],
 ["P ref_library ; lt=The Library of Alexandria|a 19th-century impression", "D 0.2,0.2,0.8,0.8 ; at=Diodorus makes it sound", "D 0.1,0.3,0.7,0.9 ; at=Pausanias says"],
 ["P ref_strabo ; lt=Strabo|engraving, 16th century; no ancient portrait survives", "P ref_strabo2 ; at=forestalled Perdiccas ; q=Ptolemy, the son of Lagus, forestalled Perdiccas by taking the body away from him|Strabo, Geography 17.1.8 (translated)"],
 ["G s3_crossing", "D 0.3,0.25,0.75,0.75 ; at=the golden carriage", "D 0.0,0.0,1.0,0.6 ; at=crossed into Egypt", "D 0.2,0.1,0.8,0.7 ; at=Ptolemy now held"],
 ["G s3_perdiccas", "D 0.1,0.0,0.7,0.8 ; at=It was a challenge"],
 ["G s3_march"],
]
PLAN['04_nile'] = [
 ["D 0.2,0.2,0.8,0.8", "D 0.4,0.3,1.0,0.9 ; at=and Alexander's infant son"],
 ["M memphis", "G m_memphis ; at=and its heart is the Nile"],
 ["G s4_fort2", "D 0.2,0.2,0.8,0.8 ; at=driven back", "G s4_night_march ; at=He marched at night", "P ref_memphis ; at=opposite Memphis ; lt=Mit Rahina|the site of ancient Memphis today", "D 0.2,0.2,0.8,0.8 ; at=If he could get his men"],
 ["G s4_elephants", "D 0.2,0.45,0.8,1.0 ; at=The water came up"],
 ["D 0.0,0.0,1.0,0.6", "D 0.3,0.0,1.0,0.55 ; at=The first men reached", "G n_swept ; at=the river became much deeper", "D 0.2,0.2,0.8,0.8 ; at=Many were swept away", "G n_croc ; at=taken by the crocodiles ; crop=0.15,0.15,0.85,0.85"],
 ["G s4_aftermath", "D 0.15,0.2,0.85,0.9 ; at=without ever reaching Ptolemy"],
 ["G s3_breakcamp", "D 0.3,0.2,1.0,0.9 ; at=Strabo says"],
 ["G s4_grain", "D 0.0,0.0,0.6,0.7 ; at=When the army of Perdiccas"],
 ["G n_nile_wide", "D 0.0,0.0,0.6,0.6 ; at=He did not want the whole world", "D 0.3,0.2,1.0,0.9 ; at=He wanted Egypt"],
]
PLAN['05_memphis'] = [
 ["G m_barge"],
 ["M alexandria", "P ref_alex_mosaic2 ; at=worthy of Alexander's glory ; crop=0.1,0.0,0.9,0.7", "D 0.2,0.1,0.8,0.6 ; at=honouring him with sacrifices"],
 ["G s5_temple", "D 0.2,0.0,0.8,0.6 ; at=with Macedonian rites", "D 0.0,0.3,0.7,1.0 ; at=under the next king"],
 ["D 0.1,0.1,0.9,0.9", "G s5_apis ; at=and its sacred bull", "G s5_site ; at=Alexandria, in those years"],
 ["G s5_founding", "D 0.4,0.3,0.9,0.95 ; at=marked out the plan", "D 0.0,0.0,0.7,0.6 ; at=He never saw"],
 ["D 0.1,0.0,0.9,0.7", "D 0.45,0.35,0.85,0.95 ; at=the body of its founder came home"],
 ["P ref_pharos ; lt=The Pharos of Alexandria|a modern reconstruction", "D 0.25,0.0,0.75,0.6 ; at=one of the Seven Wonders", "G s5_museum ; at=In its royal quarter", "D 0.2,0.2,0.8,0.8 ; at=were paid to study"],
 ["P ref_alex_harbour ; lt=The Eastern Harbour|site of the ancient royal quarter, Alexandria today"],
]
PLAN['06_sema'] = [
 ["P ref_qaitbay ; lt=Alexandria|the Citadel of Qaitbay, on the site of the Pharos", "D 0.2,0.2,0.8,0.8 ; at=The Romans sometimes"],
 ["D 0.1,0.1,0.9,0.9", "D 0.25,0.15,0.75,0.65 ; at=The Sema, he writes ; q=The Sema also, as it is called, is a part of the royal palaces.|Strabo, Geography 17.1.8 (translated)"],
 ["G s6_tombs", "D 0.0,0.0,0.65,0.8 ; at=with the founder of the city", "D 0.35,0.1,1.0,0.9 ; at=and the kings of his new dynasty"],
 ["D 0.1,0.1,0.9,0.9", "D 0.5,0.0,1.0,0.6 ; at=placed in it the bodies"],
 ["G x_dig_trench", "D 0.2,0.3,0.8,0.9 ; at=That is exactly the date"],
 ["P ref_mausoleum ; lt=The Mausoleum at Halicarnassus|a modern model", "D 0.25,0.0,0.75,0.55 ; at=rising above the royal quarter", "D 0.1,0.3,0.9,1.0 ; at=But that is an informed guess"],
 ["P ref_alex_bust2", "D 0.25,0.05,0.75,0.6 ; at=in a coffin of gold"],
]
