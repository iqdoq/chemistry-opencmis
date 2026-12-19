import {test} from 'node:test';
import assert from 'node:assert/strict';
import {validate} from './policy.js';
import {types} from './commitlint.config.js';

test('supported types with and without scope', async () => {
  for (const type of types) {
    await validate(type + ': update the parser\n\nRefs #1');
    await validate(type + '(commons): update the parser\n\nRefs #1');
  }
});

test('only a standalone tool credit block may follow an issue footer', async () => {
  const credits = '\n\nAssisted-by: Codex\nAssisted-by: Claude Code';
  const merge = 'docs(openspec): archive the 1.2.5 boundary changes (#16)\n\nRefs #12';
  assert.deepEqual(await validate(merge + credits), ['12']);
  const fix = 'fix(api)!: change output\n\nBREAKING CHANGE: migrate\nFixes #2\nRefs #2';
  await validate((fix + credits).replaceAll('\n', '\r\n'), {candidate: true});
  await assert.rejects(validate(fix.replace('Fixes #2', 'Fixes #3') + credits, {candidate: true}));
  for (const invalid of ['docs: change' + credits, merge + credits + '\nbody',
    merge + '\n\nAssisted-by: ', merge + '\n\nbody' + credits,
    merge.replace('Refs', 'body\nRefs') + credits, merge + '\n\nCo-authored-by: Someone']) {
    await assert.rejects(validate(invalid), invalid);
  }
});

test('breaking changes require both markers', async () => {
  await validate('feat(api)!: remove a method\n\nBREAKING CHANGE: use the new method\nRefs #2');
  await assert.rejects(validate('feat!: remove a method\n\nRefs #2'));
  await assert.rejects(validate('feat: update API\n\nBREAKING CHANGE: migrate\nRefs #2'));
});

test('reject invalid messages including default commitlint ignores', async () => {
  for (const message of ['', 'Merge branch main', 'v1.2.4', 'chore: update (Refs #1)',
    'ci: change\nRefs #1', 'ci: change\n\nRefs #0', 'ci: change\n\nRefs #1\n\nbody',
    'bad: change\n\nRefs #1', 'fix(): change\n\nRefs #1', 'fix: \n\nRefs #1']) {
    await assert.rejects(validate(message), message);
  }
});

test('fix candidates must close a referenced issue', async () => {
  const fix = 'fix(xml): preserve text\n\nRefs #5';
  await validate(fix);
  await validate(fix + '\nFixes #5', {candidate: true});
  await assert.rejects(validate(fix, {candidate: true}));
  await assert.rejects(validate(fix + '\nFixes #6', {candidate: true}));
});

test('only verified bot dependency commits can defer the footer until squash', async () => {
  await validate('deps: bump Maven', {bot: true});
  await assert.rejects(validate('deps: bump Maven'));
  await assert.rejects(validate('feat: bump Maven', {bot: true}));
  await assert.rejects(validate('deps: bump Maven', {bot: true, candidate: true}));
});
