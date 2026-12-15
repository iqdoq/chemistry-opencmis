import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync, spawnSync} from 'node:child_process';
import {mkdtempSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';

test('validate every new commit and the proposed and actual merge messages', t => {
  const cwd = mkdtempSync(join(tmpdir(), 'commit-check-'));
  t.after(() => rmSync(cwd, {recursive: true, force: true}));
  const git = (...args) => execFileSync('git', args, {cwd, encoding: 'utf8'}).trim();
  git('init', '-q');
  function commit(message) {
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
      'commit', '-q', '--allow-empty', '--no-gpg-sign', '-m', message);
    return git('rev-parse', 'HEAD');
  }
  const base = commit('historic message');
  const bad = commit('not conventional');
  const head = commit('fix(xml): preserve text\n\nRefs #5');
  function check(event, expected) {
    const path = join(cwd, 'event.json');
    writeFileSync(path, JSON.stringify(event));
    const result = spawnSync(process.execPath, [fileURLToPath(new URL('./check.js', import.meta.url))],
      {cwd, encoding: 'utf8', env: {...process.env, GITHUB_EVENT_PATH: path}});
    assert.equal(result.status, expected, result.stderr);
  }
  const pr = {base: {sha: base}, head: {sha: head}, user: {login: 'contributor'},
    title: 'fix(xml): preserve text', body: 'Fixes #5\nRefs #5'};
  check({pull_request: pr}, 1);
  pr.base.sha = bad;
  check({pull_request: pr}, 0);
  check({pull_request: {...pr, title: 'Missing type'}}, 1);
  check({pull_request: {...pr, body: 'Fixes #6\nRefs #6'}}, 1);
  check({before: bad, after: head}, 0);
  check({before: head, after: commit('invalid final squash')}, 1);
});
