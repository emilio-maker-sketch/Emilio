"""Reconstruction scenes for the tomb-robbery film: still prompt + motion prompt per id.
Visual rules (research.md, bible): Thebes c. 1110 BC, Twentieth Dynasty.
- Officials: white finely pleated linen robes with wide sleeves or kilts and sashes, broad collars, shaved heads or short wigs, clean-shaven.
- Workmen: plain short white kilts, shaved heads.
- Lighting: small clay oil lamps only, never candles or metal torches indoors (outdoor crowds may carry simple reed torches).
- 17th-Dynasty royal tombs at Dra Abu el-Naga: small steep mudbrick pyramids with a chapel on a desert hillside.
- 17th-Dynasty coffins: gilded anthropoid 'rishi' (feather-pattern) coffins.
No text, no modern objects, no turbans, no beards, no Arab, Roman or Greek dress, no camels."""
STYLE = (" Photorealistic cinematic film still, Ancient Egypt, Twentieth Dynasty, about 1110 BC. Natural light, 35mm film grain, "
         "shallow depth of field. No text, no writing, no modern objects, no turbans, no beards, no Arab, Roman or Greek clothing, no camels.")
REFS = {'paser': '444b353f-899a-4314-8f60-110c6443e2fc', 'pawero': '31c96adb-94c5-4ea1-b74a-30adcf454463',
        'vizier': 'fc3bf4fd-1c97-4a81-84e8-46d65b4307f2', 'amenpanefer': '5725d92c-17b2-4f97-ac55-1bcf0c4fc628'}
# id: (still prompt, motion prompt, [character refs])
S = {
 # ---- cold open
 'a01': ("Night on the west bank of Thebes: eight Egyptian workmen in white kilts walk in single file across a moonlit desert plain toward dark limestone cliffs, two carry small clay oil lamps, others carry baskets, wooden mallets and coils of rope. Wide shot, deep blue night, stars.", "The men walk slowly forward across the sand, lamps swaying, slow tracking shot.", []),
 'a02': ("Close-up at night: rough hands of an Egyptian stone-cutter holding a copper chisel and a wooden mallet beside a small clay oil lamp on rock.", "Fingers tighten on the chisel, lamp flame flickers, slow push-in.", []),
 'a03': ("Night, lamplight: faces of four Egyptian workmen with shaved heads crouching together in a rocky gully, whispering, tense eyes, oil lamp in the middle.", "They glance at each other and over their shoulders, lamp flickers, subtle handheld drift.", []),
 'a04': ("Night, oil lamp light: the Egyptian quarryman from the reference image crouching at a tunnel mouth in rock, looking back toward camera, copper chisel in hand.", "He turns his head and stares into the darkness of the tunnel, dust drifts, slow push-in.", ['amenpanefer']),
 'a05': ("Dark burial chamber lit by a single clay oil lamp: two Egyptian workmen lift the lid of a gilded anthropoid rishi coffin decorated with a feather pattern; gold glints inside.", "The lid rises slowly, golden light spills over their faces, dust in the air.", []),
 'a06': ("Close-up in lamplight: the gilded face of an ancient Egyptian royal mummy mask with inlaid eyes lying in an open feather-patterned coffin, gold amulets on the chest, a workman's hand reaching in.", "The hand slowly reaches toward the gold mask, lamp flame trembles.", []),
 'a07': ("Lamplight: hands of Egyptian thieves prying gold foil and inlays from a wooden coffin with a copper chisel, gold flakes falling into a cloth.", "The chisel levers off gold foil, flakes fall, close and tense.", []),
 'a08': ("A dark rock-cut burial chamber: a broken wooden anthropoid coffin burning, flames and smoke, scattered linen, no people.", "Flames grow and lick the coffin, smoke rises, embers float.", []),
 'a09': ("An Egyptian courtyard court session: the quarryman from the reference image stands before seated officials in white robes and speaks; a scribe writes beside him. Hard sunlight.", "He speaks calmly with small hand gestures, officials listen, the scribe writes, slow push-in.", ['amenpanefer']),
 'a10': ("Close-up: an Egyptian scribe's hand writing hieratic signs in black ink with a reed pen on a fresh papyrus roll, a palette with ink cakes beside it.", "The reed pen moves across the papyrus, leaving black strokes.", []),
 'a11': ("A 1930s museum storeroom in Brussels: on a wooden work table under a lamp lies an old painted wooden statuette of the god Osiris, about 60 cm tall, mummiform, with a crown; shelves of antiquities behind.", "Slow push-in on the statuette, dust floats in the lamplight.", []),
 'a12': ("Wide shot: a small group of Egyptian officials in white pleated linen kilts and sashes, with scribes and police carrying staffs, walk along a desert hillside of old rock tombs and two small steep mudbrick pyramids only a few metres high, the Theban cliffs behind, morning sun. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "The group walks slowly along the hillside, robes moving in the wind, slow tracking shot.", []),
 'a13': ("Dusk on the west bank of Thebes: a crowd of ancient Egyptian workmen walk along the riverbank singing and clapping, some carrying simple reed torches and wooden staffs, the Nile behind. No uniforms, no hats, no fez. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "The crowd moves past, clapping and singing, torches sway.", []),
 'a14': ("A court in a sunlit temple courtyard: the Egyptian official from the reference image stands alone in the middle while seated officials in white robes look at him coldly.", "He looks around, isolated, slow dolly out.", ['paser']),
 'a15': ("Dim room, oil lamp: a hand pushes a pile of gold rings and small gold bars across a wooden table to another hand.", "The gold slides across the table and the other hand closes over it.", []),
 # ---- city of the dead
 'a16': ("A busy street of ancient Thebes: whitewashed mudbrick houses, market stalls with baskets of grain, onions, fish and pottery, people in white linen, a temple pylon in the distance.", "People walk and trade, a donkey passes, slow drift.", []),
 'a17': ("Inside a royal tomb treasury lit by an oil lamp: gilded furniture, painted chests, jars, statues of gods and stacked offerings crowded together in a rock-cut room.", "Slow lateral move across the treasures, gold glints in the lamplight.", []),
 'a18': ("Close-up still life in an ancient Egyptian tomb: a gold broad collar with carnelian and lapis beads, folded white linen, two alabaster oil jars, a polished round bronze hand mirror with a wooden handle, clay oil lamp light. No glass, no lenses.", "Slow push-in, light glints across the gold.", []),
 'a19': ("Dusk: an Egyptian Medjay policeman in a white kilt with a long staff stands guard at the dark entrance of a rock tomb in a desert valley.", "He turns his head, scanning the valley, wind moves his kilt.", []),
 'a20': ("Two Egyptian Medjay policemen with long staffs and a hunting dog patrol a desert path between cliffs at sunrise.", "They walk toward camera along the path, the dog trots ahead.", []),
 'a21': ("A cramped rock-cut tomb corridor: two Egyptian painters in kilts paint a colourful wall scene of gods by the light of clay oil lamps, pots of paint on the floor.", "The painter's brush moves along the wall, lamp light flickers.", []),
 'a22': ("An empty throne room in an Egyptian palace: a gilded throne on a dais, painted columns, dust floating in shafts of sunlight, no people.", "Slow push-in toward the empty throne, dust drifts in the light.", []),
 'a23': ("Dusk outside a poor mudbrick house in ancient Thebes: a thin Egyptian family sits beside empty grain jars; a tired man looks toward the dark western cliffs.", "The man slowly turns his head toward the cliffs, wind stirs dust.", []),
 'a24': ("Night: a small clay oil lamp glows at the dark entrance of a tomb on a desert hillside, a silhouette of a man peeking out.", "The figure leans out and looks around, lamp light trembles.", []),
 # ---- two mayors
 'a25': ("The Egyptian official from the reference image stands in the courtyard of his house in Thebes in morning light, looking toward camera.", "He breathes and looks up toward camera, slow push-in.", ['paser']),
 'a26': ("The Egyptian police chief from the reference image stands on a desert slope below the Theban cliffs, holding his staff, half-smiling.", "He shifts his weight on the staff and smiles slightly, wind, slow push-in.", ['pawero']),
 'a27': ("The Egyptian police chief from the reference image directs a group of Medjay policemen with staffs at the entrance of a tomb valley.", "He points and the policemen move off, dust rises.", ['pawero']),
 'a28': ("In a sunlit courtyard two Egyptian scribes with papyrus rolls under their arms whisper urgently to the official from the reference image.", "The scribes lean in and whisper, he listens, frowning.", ['paser']),
 'a29': ("The elderly vizier from the reference image sits on a chair in a columned hall while the official from the second reference image bows and speaks to him; royal officials in white stand by.", "The official speaks with an urgent gesture, the vizier listens without moving.", ['vizier', 'paser']),
 'a30': ("The elderly vizier from the reference image raises his hand to give an order; a scribe at his feet writes on papyrus.", "The vizier lifts his hand and speaks, the scribe writes.", ['vizier']),
 'a31': ("The Egyptian police chief from the reference image leads a group of officials with staffs and scribes across a desert plain toward the cliffs, morning.", "The group walks toward camera, he leads with a slight smile.", ['pawero']),
 # ---- inspection
 'a32': ("An Egyptian scribe walks beside officials on a desert hillside, writing on a papyrus roll held on his forearm with a reed pen.", "He walks and writes, glancing up at the tombs.", []),
 'a33': ("Daylight: at the base of a small steep mudbrick pyramid on a desert hillside, a rough robbers' tunnel hole dug into its north side, rubble around it, Egyptian officials inspecting it.", "An official bends down to look into the hole, slow push-in.", []),
 'a34': ("Daylight: a carved limestone stela set into the face of a small mudbrick pyramid, fresh chisel marks gouged around its edge; an inspector's hand touches the marks.", "The hand runs along the chisel marks, slow push-in.", []),
 'a35': ("A small steep mudbrick pyramid with a small offering chapel stands on a desert hillside of old tombs; Egyptian officials in white approach it, morning sun, the Theban cliffs behind.", "The officials walk up toward the pyramid, slow tracking shot.", []),
 'a36': ("Inside a rock-cut tomb hall: a rough robbers' tunnel breaks through the back wall into darkness; three ancient Egyptian officials in white pleated linen kilts hold clay oil lamps and peer in. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "The officials lean toward the tunnel, lamp light reaches into the dark.", []),
 'a37': ("An empty burial chamber cut in rock, lit by an oil lamp: charred fragments of a wooden coffin, broken linen and scattered debris on the floor, nothing of value left.", "Slow push-in across the charred fragments, dust in the lamplight.", []),
 'a38': ("A second smaller burial chamber, empty except for scattered burnt wood and torn linen, lamp light from the doorway.", "The lamp light moves across the empty chamber.", []),
 'a39': ("A hillside of many small rock-cut tomb doorways in the Theban necropolis, some doorways broken open, harsh noon light.", "Slow pan across the broken tomb doorways.", []),
 'a40': ("Distant view: a wrapped ancient Egyptian body lying on the desert sand beside a broken plain wooden coffin outside a tomb doorway, respectful, no gore, wind blowing sand.", "Wind blows sand across the scene, slow push-in.", []),
 'a41': ("An Egyptian scribe pauses and lowers his reed pen, looking at a hillside of opened tombs, expression grim.", "He lowers the pen and looks away.", []),
 # ---- coppersmith
 'a42': ("Dawn on the Nile at Thebes: a wooden boat with a white sail carries the elderly vizier from the reference image and officials across the river toward the western cliffs.", "The boat glides across the water, sail fills, slow drift.", ['vizier']),
 'a43': ("An Egyptian coppersmith in his forties with a shaved head and a plain kilt, hands bound in front with rope, is led by two Medjay policemen with staffs along a desert valley.", "He walks forward between the guards, head down.", []),
 'a44': ("The same Egyptian coppersmith, blindfolded with a linen cloth, is led by the arm over rocky ground in a desert valley of tombs.", "He stumbles forward, guided by a guard's hand.", []),
 'a45': ("A guard pulls a linen blindfold from the face of an Egyptian coppersmith in a desert valley; he squints in the sun; officials watch.", "The blindfold comes off and he blinks in the sunlight.", []),
 'a46': ("An Egyptian coppersmith points nervously at an unfinished, open, empty rock-cut tomb doorway in a desert valley while officials watch.", "He raises his arm and points, officials turn to look.", []),
 'a47': ("Close-up: a raised wooden stick casts a long shadow over the face of a frightened kneeling Egyptian man, harsh sun, no violence shown.", "The shadow of the stick rises, the man flinches.", []),
 'a48': ("An Egyptian coppersmith kneels and raises his right hand to swear an oath before seated officials in white, harsh sunlight.", "He raises his hand and speaks the oath.", []),
 'a49': ("Close-up: an official's hands inspect an unbroken clay seal pressed over rope on a wooden tomb door.", "Fingers turn the clay seal to inspect it.", []),
 'a50': ("The elderly vizier from the reference image stands in a desert valley and nods, satisfied, officials around him.", "He nods slowly and turns away.", ['vizier']),
 # ---- song of exultation
 'a51': ("Dusk: a large crowd of Egyptian workmen and Medjay police with staffs and reed torches marches along the west bank, clapping and singing.", "The crowd marches past, torches sway, clapping.", []),
 'a52': ("Close-up faces in a cheering crowd of ancient Egyptian workmen at dusk, torchlight, laughing. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "They laugh and shout, torchlight flickers.", []),
 'a53': ("Dusk: wooden ferry boats packed with singing Egyptian workmen cross the Nile toward the lights of Thebes.", "The boats move across the water, people wave torches.", []),
 'a54': ("Evening in a street of Thebes near a temple gate: the official from the reference image confronts a crowd of workmen, angry, pointing at them.", "He points and shouts at the crowd, they fall silent.", ['paser']),
 'a55': ("Evening street, torchlight: an Egyptian workman with a shaved head steps forward from the crowd and answers calmly with open hands.", "He steps forward and speaks, calm and defiant.", []),
 'a56': ("Evening, torchlight: the official from the reference image raises his open hand and swears an oath, furious, a royal official in white beside him.", "He raises his hand high and speaks, intense.", ['paser']),
 'a57': ("Night: the Egyptian police chief from the reference image watches from a shadowed doorway, lit by an oil lamp.", "He narrows his eyes, lamp flickers.", ['pawero']),
 # ---- court
 'a58': ("Night: the Egyptian police chief from the reference image sits writing on a papyrus roll by the light of a clay oil lamp.", "His reed pen moves quickly, lamp flame wavers.", ['pawero']),
 'a59': ("Wide shot: a court session in a sunlit stone courtyard beside the temple of Amun at Karnak, a row of Egyptian high officials in white pleated robes seated on chairs, the elderly vizier in the centre, scribes sitting cross-legged writing, clean-shaven men in plain kilts standing before them.", "Slow dolly in toward the bench, scribes write.", ['vizier']),
 'a60': ("Slow pan along a row of seated Egyptian dignitaries in white pleated linen robes and gold collars in a temple courtyard, stern faces.", "Slow lateral pan along the row of dignitaries.", []),
 'a61': ("The official from the reference image sits on the court bench among other officials, tense, looking sideways.", "He swallows and looks sideways, uneasy.", ['paser']),
 'a62': ("The elderly vizier from the reference image speaks to the court, one hand raised, in a sunlit temple courtyard.", "He speaks firmly with a measured gesture.", ['vizier']),
 'a63': ("Three Egyptian coppersmiths in plain kilts stand before the court and shake their heads.", "They shake their heads and spread their hands.", []),
 'a64': ("Wide shot: the official from the reference image sits alone at the end of the court bench, the other officials turned away from him.", "Slow dolly out, he remains still.", ['paser']),
 'a65': ("Three Egyptian coppersmiths walk out of a temple gate into the sunlight, relieved, a priest leading them.", "They walk out through the gate into the light.", []),
 'a66': ("Close-up: a papyrus roll is tied with string, sealed with a lump of clay and placed into a large clay storage jar among other rolls.", "The sealed roll is lowered into the jar.", []),
 'a67': ("At night, by an oil lamp, the Egyptian police chief from the reference image and the elderly vizier from the second reference image talk quietly in a shadowed hall.", "They lean together and speak quietly, lamp flickers.", ['pawero', 'vizier']),
 'a68': ("The Egyptian police chief from the reference image sits confidently in his office with scribes at work around him, daylight.", "He leans back, satisfied, scribes write.", ['pawero']),
 'a69': ("A long papyrus roll unrolled on a wooden table, dense black hieratic handwriting in columns, a clay lamp beside it.", "Slow push along the columns of writing.", []),
 # ---- confession
 'a70': ("Eight clean-shaven Egyptian workmen in plain kilts stand in a line before seated officials in a temple courtyard, guarded by Medjay with staffs.", "Slow dolly along the line of accused men.", []),
 'a71': ("The quarryman from the reference image stands before the court and speaks, calm, almost matter-of-fact.", "He speaks calmly, a small shrug.", ['amenpanefer']),
 'a72': ("Lamplight inside a burial chamber: robbers lift the lid of an inner gilded feather-patterned rishi coffin; inside lies a mummy with a gold mask and gold amulets.", "The lid lifts and gold shines out.", []),
 'a73': ("Close-up: gold amulets, sacred-eye amulets and jewellery around the neck of a wrapped mummy, lamplight.", "Slow push-in across the gold amulets.", []),
 'a74': ("A wrapped mummy entirely covered in gold foil lies in an open gilded coffin, lamplight, robbers' shadows on the wall.", "The robbers' shadows move across the wall.", []),
 'a75': ("Hands of robbers collecting gold amulets and jewellery into a linen cloth by lamplight.", "Hands gather the gold into the cloth.", []),
 'a76': ("A second gilded coffin of a queen, opened, gold glinting, a robber's hand reaching in by lamplight.", "The hand reaches in and lifts a gold necklace.", []),
 'a77': ("Flames engulf two wooden coffins in a dark rock-cut chamber, robbers' silhouettes leaving through a tunnel.", "Flames rise, the silhouettes slip away.", []),
 'a78': ("By lamplight on a linen cloth, several hands divide gold into eight equal piles: crumpled gold foil stripped from coffins, gold rings, small gold amulets and broken gold inlays. No coins, no money.", "Hands push gold into eight piles.", []),
 'a79': ("Harsh sunlight: shadow on a wall of a man held down and a stick raised by a guard, only shadows visible, no blood.", "The shadow of the stick rises and falls.", []),
 'a80': ("A Nile boat carries eight bound Egyptian prisoners guarded by Medjay policemen toward the western cliffs, morning.", "The boat moves across the river.", []),
 'a81': ("On a desert hillside eight Egyptian prisoners and officials stand beside a small mudbrick pyramid; one prisoner points at it.", "The prisoner raises his arm and points at the pyramid.", []),
 # ---- twenty deben
 'a82': ("Night: Medjay policemen seize the quarryman from the reference image among tombs, torchlight, struggle.", "The police grab him and pull him away.", ['amenpanefer']),
 'a83': ("A bare mudbrick cell in a government building, the quarryman from the reference image sits against the wall, light through a high window.", "He looks up toward the window, dust in the light.", ['amenpanefer']),
 'a84': ("In a riverside office, the quarryman from the reference image hands a heavy linen bag of gold to an Egyptian scribe seated at a low table; the scribe weighs it on a balance scale.", "The scribe weighs the gold, then nods.", ['amenpanefer']),
 'a85': ("A heavy wooden door of a mudbrick cell swings open, daylight floods in.", "The door swings open slowly, light floods the room.", []),
 'a86': ("Close-up: gold rings and pieces on the pan of an ancient Egyptian balance scale with stone weights.", "The scale pans settle.", []),
 'a87': ("Night: a group of Egyptian men hand the quarryman from the reference image a share of gold in a dark courtyard.", "A hand passes him a small bag, he smiles.", ['amenpanefer']),
 'a88': ("Night, wide: many small lamp lights moving among dozens of tomb entrances across a hillside of the Theban necropolis, bands of robbers.", "The lights move among the tombs, slow push-in.", []),
 'a89': ("Night: several gangs of Egyptian men digging at different tomb entrances on a hillside, lamplight, baskets of rubble.", "They dig and haul baskets, lamps flicker.", []),
 'a90': ("A scribe writes a report on papyrus in a court; officials seal it for a messenger.", "The scribe writes, an official presses a seal.", []),
 'a91': ("Dawn: two Egyptian men run away across the desert, looking back, long shadows.", "They run across the sand, glancing back.", []),
 'a92': ("Shadowed storeroom of a temple used as a prison, men sitting chained to a wall, a guard at the door.", "The guard closes the door, light narrows.", []),
 # ---- papyrus in the statue
 'a93': ("1935, Brussels museum workroom: a middle-aged scholar in a 1930s suit with round glasses examines a painted wooden Osiris statuette at a desk under a lamp.", "He turns the statuette in his hands, examining it.", []),
 'a94': ("Close-up: a small flap of ancient brown linen sticking out from a hole under the feet of a wooden statuette.", "Fingers gently pull the linen flap.", []),
 'a95': ("Close-up: hands in a 1930s suit slowly draw a rolled brown papyrus out of the hollow base of a wooden statuette.", "The papyrus roll slides out of the statuette.", []),
 'a96': ("Close-up: hands carefully unrolling an ancient papyrus covered in black hieratic writing on a desk under a lamp, 1930s.", "The papyrus unrolls, revealing columns of writing.", []),
 'a97': ("19th-century antiquities dealer's backroom: a man cuts an ancient papyrus scroll in half with a knife by lamplight, artefacts on shelves.", "The knife slices through the scroll.", []),
 # ---- never stopped
 'a98': ("Another court session years later in an Egyptian temple courtyard: seated officials in white pleated linen robes question a line of standing suspects in plain kilts, Medjay guards with staffs. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "Slow push-in on the court.", []),
 'a99': ("An ancient Egyptian suspect in a plain kilt raises his hand to swear an oath before seated officials in white linen robes, temple courtyard. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "He raises his hand and speaks.", []),
 'a100': ("A frightened ancient Egyptian suspect in a plain kilt raises both hands and blurts out a confession before the court in a temple courtyard. All men clean-shaven with shaved heads, bare-chested in short white linen kilts; no headcloths, no tunics, no robes over the head.", "He throws up his hands and speaks quickly.", []),
 'a101': ("An ancient Egyptian woman in a close-fitting white linen sheath dress with a broad bead collar and a long black braided wig stands before seated Egyptian officials in white pleated robes and answers questions, a scribe sitting cross-legged writing. Officials clean-shaven with shaved heads. No Greek or Roman clothing.", "She answers, the official leans forward.", []),
 'a102': ("Robbers with oil lamps creep down a long painted corridor of a royal tomb in the Valley of the Kings.", "They move deeper down the corridor, lamplight on painted walls.", []),
 # ---- priests
 'a103': ("Night: Egyptian priests with shaved heads in white linen carry a wrapped mummy on a wooden stretcher along a desert path, lamps.", "The procession moves slowly along the path.", []),
 'a104': ("Inside a workshop, priests rewrap a damaged mummy with fresh linen bandages by lamplight.", "Hands wind the linen around the mummy.", []),
 'a105': ("Close-up: a priest writes a short line of black hieratic on a strip of linen with a reed pen.", "The pen writes on the linen.", []),
 'a106': ("Priests drag plain wooden coffins on wooden sledges across the desert at dawn.", "The sledges slide across the sand.", []),
 'a107': ("Plain wooden coffins with no gold lined up in a dim rock-cut corridor, lamp light.", "Slow push down the row of plain coffins.", []),
 'a108': ("A narrow dark shaft entrance in the base of the high limestone cliffs behind Deir el-Bahari at dusk, priests carrying a coffin toward it.", "The priests carry the coffin toward the shaft.", []),
 'a109': ("A long dark corridor deep in rock crowded with stacked coffins and bundles, dust, no people.", "Slow push into the dark corridor.", []),
 # ---- 1881
 'a110': ("1870s Upper Egypt, night: three Egyptian village men in long galabiyas and turbans by lamplight examine a small ancient statuette at a mudbrick house.", "They pass the statuette between them, whispering.", []),
 'a111': ("1870s antiquities shop in Luxor: a European tourist in Victorian clothes examines ancient Egyptian objects offered by a dealer in a galabiya.", "The tourist lifts a small object to the light.", []),
 'a112': ("July 1881, a European man in a Victorian white suit is lowered by rope into a deep shaft in the Theban cliffs, Egyptian workmen in galabiyas hold the rope.", "He is lowered slowly into the shaft.", []),
 'a113': ("Lamplight in a narrow corridor deep underground: ancient coffins stacked against the walls, a Victorian explorer's lamp illuminating painted coffin faces.", "The lamp light moves across the coffin faces.", []),
 'a114': ("1881: Egyptian workmen in galabiyas carry ancient coffins onto a 19th-century Nile steamer at Luxor.", "Workmen carry a coffin up the gangplank.", []),
 'a115': ("Desert wind blows sand over the stone entrance of a buried tomb in a valley, slowly covering it, golden light.", "Sand blows and slowly buries the entrance.", []),
}
# Some scenes belong to the 19th/20th century: STYLE is swapped for these.
MODERN = {'a11', 'a93', 'a94', 'a95', 'a96', 'a97', 'a110', 'a111', 'a112', 'a113', 'a114'}
STYLE_MODERN = " Photorealistic cinematic film still, period accurate, natural light, 35mm film grain, shallow depth of field. No text, no modern smartphones or cars."

def requests():
    out = []
    for i, (k, (p, m, refs)) in enumerate(S.items()):
        prm = {'model': 'auto', 'use_case': 'film_story', 'aspect_ratio': '16:9', 'resolution': '2k',
               'prompt': p + (STYLE_MODERN if k in MODERN else STYLE)}
        if refs: prm['medias'] = [{'role': 'image_references', 'value': REFS[r]} for r in refs]
        out.append({'index': i, 'id': k, 'params': prm, 'motion': m})
    return out

if __name__ == '__main__':
    import json
    r = requests(); b = {}
    for j in range(0, len(r), 12):
        b[f'b{j//12}'] = [{'index': x['index'], 'params': x['params']} for x in r[j:j + 12]]
    json.dump({'batches': b, 'ids': [x['id'] for x in r], 'motion': {x['id']: x['motion'] for x in r}}, open('build/still_req.json', 'w'))
    print(len(r), 'scenes', len(b), 'batches')
