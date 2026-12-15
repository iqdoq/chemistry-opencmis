import lint from '@commitlint/lint';
import config, { issues } from './commitlint.config.js';

export async function validate(message, {bot = false, candidate = false} = {}) {
  if (!message.trim()) throw new Error('Empty message');
  const rules = {...config.rules};
  if (bot && message.startsWith('deps: ') && !candidate) rules['public-issue'] = [0];
  const result = await lint(message, rules, {
    defaultIgnores: false, plugins: config.plugins, parserOpts: config.parserPreset.parserOpts
  });
  if (!result.valid) throw new Error(result.errors.map(error => error.message).join('\n'));
  const refs = issues(message);
  if (candidate && /^fix[(!:]/.test(message) && !issues(message, 'Fixes').some(id => refs.includes(id))) {
    throw new Error('Include matching Fixes #N and Refs #N trailers for fixes');
  }
  return refs;
}
