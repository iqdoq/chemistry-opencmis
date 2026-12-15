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
