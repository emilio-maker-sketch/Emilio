"""Satellite map scenes for the Tutankhamun film (reuses maps_pp.render with these scenes; real coordinates)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maps_pp as M
def ll(p): return {'lon': p[0], 'lat': p[1]}
VOK = (32.6014, 25.7402); THE = (32.6396, 25.6872); CAI = (31.2357, 30.0444); AMA = (30.896, 27.645); HAT = (34.615, 40.0197)
ABY = (31.9192, 26.1847); DEB = (32.6065, 25.7383); MEM = (31.2508, 29.8447)
M.SCENES = {
 'valley': dict(s=(30, 30), bounds=[24.5, 37.0, 21.5, 32.5], zmax=7,
     cam=[{'t': 0, **ll((30.5, 27.0)), 'z': 1.0}, {'t': 4.4, **ll((32.4, 25.9)), 'z': 2.6}],
     places=[{'text': 'Valley of the Kings', 'sub': 'Thebes, modern Luxor', **ll(VOK), 'style': 'major', 't': 1.2, 'off': [70, -70]},
             {'text': 'Cairo', **ll(CAI), 't': 0.3, 'off': [-50, -60]}],
     regions=[{'text': 'EGYPT', **ll((29.0, 26.8)), 'size': 44, 't': 0.2}]),
 'west_bank': dict(s=(256, 258), bounds=[32.56, 32.66, 25.70, 25.77], zmax=14,
     cam=[{'t': 0, **ll((32.61, 25.737)), 'z': 1.0}, {'t': 13.0, **ll((32.604, 25.738)), 'z': 1.35}],
     places=[{'text': 'Valley of the Kings', **ll(VOK), 'style': 'major', 't': 0.5, 'off': [-80, -70]},
             {'text': 'Deir el-Bahari', 'sub': 'the hiding place was in these cliffs', **ll(DEB), 't': 8.6, 'off': [80, 70]}]),
 'amarna': dict(s=(221, 223), bounds=[29.4, 34.2, 24.6, 29.0], zmax=9,
     cam=[{'t': 0, **ll((32.2, 26.0)), 'z': 1.5}, {'t': 12.0, **ll((31.6, 26.8)), 'z': 1.05}],
     places=[{'text': 'Thebes', **ll(THE), 'style': 'major', 't': 0.2, 'off': [60, 60]},
             {'text': 'Akhetaten', 'sub': 'modern Amarna', **ll(AMA), 'style': 'major', 't': 3.4, 'off': [-80, -70]}],
     routes=[{'pts': [list(THE), list(AMA)], 'bend': 0.12, 'style': 'land', 't': 1.0, 'len': 2.6, 'label': 'about 280 km', 'lpos': 0.5, 'arrow': True}],
     note='Route shown as a straight line'),
 'hittite': dict(s=(434, 436), bounds=[23.0, 44.0, 22.0, 43.0], zmax=7,
     cam=[{'t': 0, **ll((31.5, 28.0)), 'z': 1.25}, {'t': 15.0, **ll((33.5, 35.0)), 'z': 1.0}],
     places=[{'text': 'Thebes', **ll(THE), 't': 0.3, 'off': [60, 60]}, {'text': 'Memphis', **ll(MEM), 't': 0.6, 'off': [-70, -50]},
             {'text': 'Hattusa', 'sub': 'Hittite capital', **ll(HAT), 'style': 'major', 't': 4.0, 'off': [70, -70]}],
     regions=[{'text': 'EGYPT', **ll((29.0, 26.0)), 'size': 40, 't': 0.2}, {'text': 'HITTITE KINGDOM', **ll((33.0, 39.0)), 'size': 34, 't': 4.6}],
     note='Borders not shown; capitals only'),
 'zannanza': dict(s=(449, 453), bounds=[23.0, 44.0, 22.0, 43.0], zmax=7,
     cam=[{'t': 0, **ll((34.0, 37.5)), 'z': 1.25}, {'t': 9.0, **ll((33.5, 34.0)), 'z': 1.1}],
     places=[{'text': 'Hattusa', **ll(HAT), 'style': 'major', 't': 0.2, 'off': [70, -70]}, {'text': 'Egypt', **ll(MEM), 't': 0.2, 'off': [-70, 50]},
             {'text': 'Prince Zannanza dies on the way', 'sub': 'where and how is unknown', **ll((36.0, 35.2)), 't': 4.2, 'off': [90, 0]}],
     routes=[{'pts': [list(HAT), [35.8, 37.2], [36.0, 35.2]], 'style': 'land', 't': 1.0, 'len': 3.0, 'arrow': False}],
     note='Route illustrative; the place of his death is unknown'),
 'abydos': dict(s=(464, 465), bounds=[30.9, 33.4, 25.1, 27.0], zmax=10,
     cam=[{'t': 0, **ll((32.3, 25.9)), 'z': 1.2}, {'t': 11.0, **ll((32.0, 26.15)), 'z': 1.7}],
     places=[{'text': 'Abydos', 'sub': 'temple of Seti I', **ll(ABY), 'style': 'major', 't': 0.6, 'off': [-80, -70]}, {'text': 'Thebes', **ll(THE), 't': 0.2, 'off': [60, 60]}]),
}
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(M.SCENES)): M.render(n)
