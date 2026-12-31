"""Re-render the given parts of the 16-part render, then concatenate all parts into build/film_video.mp4."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
from multiprocessing import Pool
R = film.ROOT; N = int(round(film.TL['total'] * film.FPS)); b = [round(N * k / 16) for k in range(17)]
ks = [int(x) for x in sys.argv[1:]]
jobs = [(b[k], b[k + 1], os.path.join(R, 'build', 'parts', f'p{k:02d}.mp4')) for k in ks]
with Pool(2, maxtasksperchild=1) as p: p.starmap(film.render_part, jobs)
lst = os.path.join(R, 'build', 'parts', 'list.txt')
open(lst, 'w').write(''.join(f"file '{os.path.join(R, 'build', 'parts', f'p{k:02d}.mp4')}'\n" for k in range(16)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(R, 'build', 'film_video.mp4')], check=True)
print('RERENDER_DONE', flush=True)
