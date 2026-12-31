"""Satellite map scenes for the tomb-robbery film (maps_pp.render, real coordinates)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maps_pp as M
def ll(p): return {'lon': p[0], 'lat': p[1]}
KAR = (32.6573, 25.7188); LUX = (32.6390, 25.6995); VOK = (32.6014, 25.7402); DEB = (32.6065, 25.7383)
DRA = (32.6235, 25.7355); DEM = (32.6018, 25.7283); MHB = (32.6006, 25.7195); VOQ = (32.5927, 25.7283)
THE = (32.6396, 25.6872); MEM = (31.2508, 29.8447); PIR = (31.8215, 30.7989)
BRU = (4.3517, 50.8503); NYC = (-74.006, 40.7128)
M.SCENES = {
 'thebes': dict(s=(22, 25), bounds=[32.55, 32.70, 25.67, 25.77], zmax=13,
     cam=[{'t': 0, **ll((32.635, 25.715)), 'z': 1.0}, {'t': 16.0, **ll((32.625, 25.722)), 'z': 1.25}],
     places=[{'text': 'Karnak', 'sub': 'temple of Amun', **ll(KAR), 'style': 'major', 't': 1.0, 'off': [80, -60]},
             {'text': 'Luxor temple', **ll(LUX), 't': 1.6, 'off': [80, 60]},
             {'text': 'Valley of the Kings', **ll(VOK), 'style': 'major', 't': 7.0, 'off': [-90, -70]},
             {'text': 'Deir el-Bahari', **ll(DEB), 't': 8.0, 'off': [80, -50]},
             {'text': 'Medinet Habu', **ll(MHB), 't': 9.0, 'off': [-80, 60]}],
     regions=[{'text': 'EAST BANK · the living', **ll((32.668, 25.708)), 'size': 30, 't': 3.2},
              {'text': 'WEST BANK · the dead', **ll((32.585, 25.700)), 'size': 30, 't': 6.4}]),
 'north': dict(s=(37, 37), bounds=[29.0, 34.5, 24.5, 31.8], zmax=8,
     cam=[{'t': 0, **ll((32.4, 26.2)), 'z': 1.3}, {'t': 5.4, **ll((31.9, 28.6)), 'z': 1.0}],
     places=[{'text': 'Thebes', **ll(THE), 'style': 'major', 't': 0.2, 'off': [70, 50]},
             {'text': 'Memphis', **ll(MEM), 't': 1.4, 'off': [-80, 40]},
             {'text': 'Pi-Ramesses', 'sub': 'royal residence in the Delta', **ll(PIR), 'style': 'major', 't': 2.0, 'off': [90, -60]}]),
 'dra': dict(s=(54, 54), bounds=[32.58, 32.65, 25.71, 25.76], zmax=15,
     cam=[{'t': 0, **ll((32.615, 25.735)), 'z': 1.0}, {'t': 3.5, **ll((32.621, 25.735)), 'z': 1.35}],
     places=[{'text': 'Dra Abu el-Naga', 'sub': 'tombs of the 17th-Dynasty kings', **ll(DRA), 'style': 'major', 't': 0.4, 'off': [90, -60]},
             {'text': 'Deir el-Bahari', **ll(DEB), 't': 1.0, 'off': [-80, -50]}]),
 'halves': dict(s=(202, 202), bounds=[-90.0, 20.0, 25.0, 62.0], zmax=4,
     cam=[{'t': 0, **ll((-35.0, 46.0)), 'z': 1.0}, {'t': 6.0, **ll((-35.0, 46.0)), 'z': 1.05}],
     places=[{'text': 'Brussels', 'sub': 'upper half · Royal Museums of Art and History', **ll(BRU), 'style': 'major', 't': 0.4, 'off': [-60, -70]},
             {'text': 'New York', 'sub': 'lower half · Morgan Library', **ll(NYC), 'style': 'major', 't': 1.6, 'off': [60, 70]}]),
}
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(M.SCENES)): M.render(n)
