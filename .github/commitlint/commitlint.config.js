import conventional from '@commitlint/config-conventional';

export const types = ['fix', 'feat', 'security', 'deps', 'refactor', 'test', 'docs', 'ci', 'build', 'chore'];
const header = /^([a-z]+)(?:\(([a-z0-9][a-z0-9._/-]*)\))?(!)?: (\S.*)$/;

export function trailers(message) {
  const sections = message.trimEnd().split(/\r?\n[ \t]*\r?\n/);
  if (sections.length < 2) return [];
  const last = sections.at(-1).split(/\r?\n/);
  // A merge editor may separate the tool credits from the issue footer.
  if (sections.length >= 3 && last.every(line => /^Assisted-by: \S/.test(line))) {
    const previous = sections.at(-2).split(/\r?\n/);
    if (previous.every(line => /^(?:(?:Refs|Fixes) #[1-9][0-9]*|BREAKING CHANGE: \S.*)$/.test(line))) {
      return [...previous, ...last];
    }
  }
  return last;
}

export function issues(message, keyword = 'Refs') {
  const pattern = new RegExp('^' + keyword + ' #([1-9][0-9]*)$');
  return trailers(message).flatMap(line => line.match(pattern)?.slice(1) ?? []);
}

const policy = {
  rules: {
    'project-header': ({header: text}) => [
      header.test(text), 'Use type(scope): summary or type: summary with an optional ! before the colon'
    ],
    'public-issue': ({raw}) => [
      issues(raw).length > 0, 'End the message with a blank line and a Refs #N trailer'
    ],
    'breaking-pair': ({header: text, raw}) => {
      const marked = Boolean(text.match(header)?.[3]);
      const lines = raw.split(/\r?\n/).filter(line => /^BREAKING[ -]CHANGE:/.test(line));
      const valid = lines.length === 1 && trailers(raw).includes(lines[0]) &&
        /^BREAKING CHANGE: \S/.test(lines[0]);
      return [marked ? valid : !lines.length, 'Use ! and a BREAKING CHANGE: explanation together'];
    }
  }
};

export default {
  defaultIgnores: false,
  parserPreset: {name: 'project', parserOpts: {
    headerPattern: header,
    headerCorrespondence: ['type', 'scope', 'breaking', 'subject']
  }},
  plugins: [policy],
  rules: {
    ...conventional.rules,
    'type-enum': [2, 'always', types],
    'header-breaking-change': [0],
    'subject-case': [0],
    'body-max-line-length': [0],
    'footer-max-line-length': [0],
    'project-header': [2, 'always'],
    'public-issue': [2, 'always'],
    'breaking-pair': [2, 'always']
  }
};
