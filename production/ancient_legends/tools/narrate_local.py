"""Narration with Kokoro (free, local), voice bm_lewis.

  python3 tools/narrate_local.py [chapter_id ...]
Writes build/narration/<chapter>/<para>.wav and build/narration/<chapter>.json
"""
import os, sys, re, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script_parse import chapters, ROOT

OUT = os.path.join(ROOT, 'build', 'narration')
VOICE, SPEED, LANG, SR, GAP = 'bm_lewis', 0.92, 'en-gb', 24000, 0.38
SUBS = [('Ugarit', 'Oo-ga-reet'), ('Minet el-Beida', 'Mee-net el Bay-da'), ('Ras Shamra', 'Rass Sham-ra'), ('Schaeffer', 'Shef-fer'), ('Ugaritic', 'Oo-ga-rit-ik'),
        ('Hurrian', 'Hoo-ree-an'), ('Canaanite', 'Kay-nan-ite'), ('Olmecs', 'Ol-meks'), ('Olmec', 'Ol-mek'), ('Melgar', 'Mel-gar'), ('Tuxtla', 'Toosh-tla'),
        ('San Lorenzo', 'San Lo-ren-zo'), ('La Venta', 'La Ven-ta'), ('Mauch', 'Mowk'), ('Randall-MacIver', 'Randall Mac-Iver'), ('Caton-Thompson', 'Kay-ton Tomson'),
        ('Shona', 'Show-na'), ('Swahili', 'Swa-hee-lee'), ('Meroitic', 'Meh-ro-it-ik'), ('Meroë', 'Meh-ro-ee'), ('Piye', 'Pee-yeh'), ('Taharqa', 'Ta-har-ka'),
        ('kandake', 'kan-da-kay'), ('Aksum', 'Ak-soom'), ('Ferlini', 'Fer-lee-nee'), ('Amanishakheto', 'Ah-mah-nee-sha-keh-to'), ('Kush', 'Koosh'),
        ('Burckhardt', 'Burk-hart'), ('Wadi Musa', 'Wah-dee Moo-sa'), ('Nabataeans', 'Na-ba-tee-ans'), ('Nabataean', 'Na-ba-tee-an'), ('Siq', 'Seek'),
        ('Oppert', 'Op-pair'), ('Halévy', 'Ah-lay-vee'), ('Telloh', 'Tel-lo'), ('Girsu', 'Geer-soo'), ('Puabi', 'Poo-ah-bee'), ('Uruk', 'Oo-rook'),
        ('Knossos', 'Kuh-nos-os'), ('Minoans', 'Mi-no-ans'), ('Minoan', 'Mi-no-an'), ('Kalokairinos', 'Ka-lo-kay-ree-nos'), ('Heraklion', 'Heh-rak-lee-on'),
        ('Phaistos', 'Fes-tos'), ('Malia', 'Ma-lee-a'), ('Zakros', 'Zak-ros'), ('Thera', 'Theer-a'), ('Akrotiri', 'Ak-ro-tee-ree'), ('pithoi', 'pith-oy'),
        ('Harappa', 'Ha-rap-pa'), ('Harappan', 'Ha-rap-pan'), ('Mohenjo-daro', 'Mo-hen-jo Daa-ro'), ('Sahni', 'Saa-nee'), ('Banerji', 'Ban-er-jee'),
        ('Lothal', 'Lo-tal'), ('Hittites', 'Hit-tites'), ('Hattusa', 'Hat-too-sa'), ('Boğazköy', 'Bo-az-koy'), ('Winckler', 'Vink-ler'), ('Makridi', 'Mak-ree-dee'),
        ('Hattusili', 'Hat-too-see-lee'), ('Hrozný', 'Hroz-nee'), ('Bedřich', 'Bed-rzhikh'), ('Kheta', 'Keh-ta'), ('Hatti', 'Hat-tee'), ('Kadesh', 'Kay-desh'),
        ('Wilusa', 'Wi-loo-sa'), ('Alaksandu', 'A-lak-san-doo'), ('Ahhiyawa', 'Ah-hee-ya-wa'), ('Hisarlık', 'His-ar-lik'), ('Schliemann', 'Shlee-man'),
        ('Dörpfeld', 'Derp-felt'), ('Blegen', 'Bleg-en'), ('Korfmann', 'Korf-man'), ('Alexandros', 'Al-ex-an-dros'), ('Ilios', 'Ill-ee-os'),
        ('Achaeans', 'A-kee-ans'), ('Sayce', 'Sayss'), ('Shaeffer', 'Shef-fer')]
SUBS = [('Hierapolis', 'Hi-er-ap-olis'), ('Pamukkale', 'Pa-mook-ka-leh'), ('Galli', 'Gal-lee'), ('Cybele', 'Sib-eh-lee'), ("D'Andria", 'Dan-dree-a'),
        ('Kore', 'Kor-ay'), ('Acharaca', 'A-ka-ra-ka'), ('Heracleion', 'Heh-ra-klay-on'), ('Thonis', 'Tho-nis'), ('Nectanebo', 'Nek-ta-nee-bo'), ('Naukratis', 'Now-kra-tis'),
        ('Neith', 'Nayth'), ('Sais', 'Sah-is'), ('Goddio', 'God-dee-o'), ('Hapy', 'Hah-pee'), ('Aboukir', 'Ab-oo-keer'), ("L'Orient", 'Lor-ee-on'),
        ('Pazyryk', 'Pa-zi-rik'), ('Rudenko', 'Roo-den-ko'), ('Arzhan', 'Ar-zhan'), ('Tovsta Mohyla', 'Tov-sta Mo-hi-la'), ('Ukok', 'Oo-kok'), ('Polosmak', 'Po-los-mak'),
        ('Biran', 'Bee-ran'), ('Hazael', 'Ha-za-el'), ('Mesha', 'May-sha'), ('Khirbet Qeiyafa', 'Keer-bet Kay-ya-fa'), ('Sennacherib', 'Sen-nak-er-ib'),
        ('Shalmaneser', 'Shal-ma-nee-zer'), ('Ahaziah', 'A-ha-zai-a'), ('Jehu', 'Jee-hoo'), ('Puduhepa', 'Poo-doo-hep-a'), ('Muwatalli', 'Moo-wa-tal-lee'),
        ('Carchemish', 'Kar-keh-mish'), ('Makridi', 'Mak-ree-dee'), ('Kephala', 'Keh-fa-la'), ('Thucydides', 'Thoo-sid-i-deez'), ('Keftiu', 'Kef-tee-oo'),
        ('labrys', 'lab-ris'), ('Pausanias', 'Paw-say-nee-as'), ('Aegisthus', 'Ee-jis-thus'), ('Atreus', 'Ay-tree-us'), ('Mycenaean', 'My-se-nee-an'),
        ('Mycenae', 'My-see-nee'), ('Pylos', 'Pie-los'), ('Wilios', 'Wil-ee-os'), ('Aeneas', 'Ee-nee-as'), ('Hrozný', 'Hroz-nee'), ('Bedřich', 'Bed-rzhikh'),
        ('beit David', 'bayt Da-veed'), ('Beit David', 'Bayt Da-veed'), ('Olbia', 'Ol-bee-a'), ('Solokha', 'So-lo-kha'), ('Yazılıkaya', 'Ya-zuh-luh-ka-ya'), ('Hebat', 'Heh-bat'),
        ('Idanthyrsus', 'Eye-dan-thur-sus'), ('Stamatakis', 'Sta-ma-ta-kis'), ('Panagiotis', 'Pa-na-yo-tis'), ('Kültepe', 'Kool-teh-peh'), ('Kanesh', 'Ka-nesh'),
        ('Nesite', 'Nee-site'), ('Nesa', 'Neh-sha'), ('Siloam', 'Sigh-lo-am')] + SUBS
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def two(n): return ONES[n] if n < 20 else TENS[n // 10] + ('' if n % 10 == 0 else '-' + ONES[n % 10])
def year(n):
    hi, lo = divmod(n, 100)
    return two(hi) + (' hundred' if lo == 0 else ' ' + (('oh ' + ONES[lo]) if lo < 10 else two(lo)))
def norm(t):
    for a, b in SUBS: t = t.replace(a, b)
    return re.sub(r'\b(1[0-9]{3})\b', lambda m: year(int(m.group(1))), t)
def sentences(p): return [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"‘“])', p) if x.strip()]

def main():
    k = Kokoro('/home/user/models/kokoro-v1.0.onnx', '/home/user/models/voices-v1.0.bin')
    only = sys.argv[1:]; total = 0
    for ch in chapters():
        if only and ch['id'] not in only: continue
        done = os.path.join(OUT, ch['id'] + '.json')
        if not only and os.path.exists(done) and len(json.load(open(done))['paras']) == len(ch['paras']):
            total += sum(p['dur'] for p in json.load(open(done))['paras']); continue
        d = os.path.join(OUT, ch['id']); os.makedirs(d, exist_ok=True)
        rec = {'id': ch['id'], 'title': ch['title'], 'paras': []}
        for i, p in enumerate(ch['paras']):
            chunks, sents, t = [], [], 0.0
            for s in sentences(p['text']):
                a, sr = k.create(norm(s), voice=VOICE, speed=SPEED, lang=LANG)
                nz = np.where(np.abs(a) > 0.01)[0]
                if len(nz): a = a[max(0, nz[0] - 600): nz[-1] + 1200]
                sents.append({'text': s, 'start': round(t, 3), 'end': round(t + len(a) / SR, 3)})
                chunks += [a, np.zeros(int(GAP * SR), dtype=a.dtype)]; t += len(a) / SR + GAP
            audio = np.concatenate(chunks[:-1]); wav = os.path.join(d, f'{i:02d}.wav'); sf.write(wav, audio, SR)
            rec['paras'].append({'wav': os.path.relpath(wav, ROOT), 'dur': round(len(audio) / SR, 3), 'sentences': sents})
            total += len(audio) / SR
        json.dump(rec, open(os.path.join(OUT, ch['id'] + '.json'), 'w'), indent=1)
        print(ch['id'], f"{sum(p['dur'] for p in rec['paras'])/60:.1f} min", flush=True)
    print(f'TOTAL {total/60:.1f} min')

if __name__ == '__main__': main()
