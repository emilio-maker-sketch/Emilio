#!/usr/bin/env node
/**
 * selftest.mjs - end-to-end checks for the renderer and the animation helpers.
 *
 *   node scripts/selftest.mjs                              run everything
 *   node scripts/selftest.mjs --test-name-pattern="--qa"   only the tests whose name matches
 *   SELFTEST_CONCURRENCY=1 node scripts/selftest.mjs       one file at a time
 *   SELFTEST_FILES=cli,unit node scripts/selftest.mjs      only these files (scripts/selftest/<name>.test.mjs)
 *   SELFTEST_TIMEOUT=600 node scripts/selftest.mjs         allow each render up to 600 s (default 180; for slow
 *                                                          machines, such as software WebGL without a GPU)
 *
 * The tests live in scripts/selftest/*.test.mjs, one file per area. Most of their time is spent waiting for Chrome
 * and ffmpeg, so the files run in parallel processes (by default half the CPU threads, 2 to 5 at a time).
 * Uses only Node's built-in test runner, ffmpeg/ffprobe and Chrome. Needs no network and no npm packages.
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), 'selftest');
const all = fs.readdirSync(dir).filter((f) => f.endsWith('.test.mjs')).sort().map((f) => f.replace(/\.test\.mjs$/, ''));
const only = (process.env.SELFTEST_FILES || '').split(',').map((s) => s.trim()).filter(Boolean);
const unknown = only.filter((name) => !all.includes(name));
if (unknown.length) {
  console.error(`SELFTEST_FILES: no test file named ${unknown.join(', ')} (there are: ${all.join(', ')})`);
  process.exit(2);
}
const files = (only.length ? only : all).map((name) => path.join(dir, `${name}.test.mjs`));
const cpus = typeof os.availableParallelism === 'function' ? os.availableParallelism() : os.cpus().length;
const concurrency = Number(process.env.SELFTEST_CONCURRENCY) || Math.max(2, Math.min(5, Math.floor(cpus / 2)));

const r = spawnSync(process.execPath, ['--test', `--test-concurrency=${concurrency}`, '--test-reporter=spec', ...process.argv.slice(2), ...files], { stdio: 'inherit' });
process.exitCode = r.status ?? 1;
