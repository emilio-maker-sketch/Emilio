// Self-test: the Blender template, run only where `blender` is on PATH. Run all files with: node scripts/selftest.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { probe, root, tmp } from './helpers.mjs';

const template = path.join(root, 'templates', 'blender', 'render_blender.py');
const hasBlender = spawnSync('blender', ['--version'], { encoding: 'utf8', timeout: 60000 }).status === 0;

test('the Blender template renders a frame into the --out folder', { skip: !hasBlender && 'blender is not on PATH' }, () => {
  // A relative --out, run from an empty folder: before #67 Blender resolved it against the drive root and the frames
  // went to C:\frames\ on Windows. On the CPU, so it runs the same with or without a GPU (and is faster for one tiny
  // frame than loading the GPU kernels). --python-exit-code makes an error in the script fail the run.
  const cwd = fs.mkdtempSync(path.join(tmp, 'blender-'));
  const r = spawnSync('blender', ['-b', '--python-exit-code', '1', '-P', template, '--',
    '--out', 'frames', '--frames', '1', '--res', '320x180', '--samples', '4', '--device', 'cpu'],
  { cwd, encoding: 'utf8', timeout: 120000 });
  const out = `${r.stdout || ''}${r.stderr || ''}`;
  assert.equal(r.status, 0, out);
  const frame = path.join(cwd, 'frames', 'frame_0001.png');
  assert.ok(fs.existsSync(frame), `no frame_0001.png in ${path.join(cwd, 'frames')}:\n${out}`);
  const { width, height } = probe(frame).video;
  assert.deepEqual([width, height], [320, 180]);
});
