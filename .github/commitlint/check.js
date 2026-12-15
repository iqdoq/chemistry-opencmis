import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {validate} from './policy.js';

// Published before adoption. Never add branch names or date-based exemptions.
const historical = new Set([
  'e97c0b8041f6146a51b8daca64faaf532b783286',
  '22e3dc97b1b2b129b8137f6b1c4c163d92696740',
  'ba0a04f76d26d51d3af5869d090edc360bb6d30b',
  '9c20e406e02cc935361a86c98cf6fdad13255716',
  '4e551834e445f5612a6b274c317aa23e6cdd91b1',
  '4e06830e55409d48fa2dbe1a320b3f86f2163d16',
  '9ae94f2181b1de26cce976673d03c1e1e4893427',
  '94d8eabb5dae0991ad5b0fb0cfe78c5d53f326a2',
]);

const git = (...args) => execFileSync('git', args, {encoding: 'utf8'}).trimEnd();
const event = JSON.parse(readFileSync(process.env.GITHUB_EVENT_PATH, 'utf8'));
const pr = event.pull_request;
const base = pr ? pr.base.sha : event.before;
const head = pr ? pr.head.sha : event.after;
if (![base, head].every(sha => /^[0-9a-f]{40}$/.test(sha))) throw new Error('Missing Git range');

async function verifiedBot(sha) {
  if (pr?.user.login !== 'dependabot[bot]') return false;
  const url = new URL('/repos/' + process.env.GITHUB_REPOSITORY + '/commits/' + sha, process.env.GITHUB_API_URL);
  const response = await fetch(url, {headers: {Authorization: 'Bearer ' + process.env.GITHUB_TOKEN}});
  if (!response.ok) throw new Error('Unable to verify Dependabot commit');
  const data = await response.json();
  return data.author?.login === 'dependabot[bot]' && data.commit.verification.verified;
}

const range = git('rev-list', ...(pr ? [] : ['--first-parent']), base + '..' + head);
const refs = new Set();
for (const sha of range.split('\n').filter(Boolean)) {
  if (historical.has(sha)) continue;
  console.log('Checking ' + sha);
  const message = git('show', '-s', '--format=%B', sha);
  const ids = await validate(message, {bot: await verifiedBot(sha)});
  ids.forEach(id => refs.add(id));
}
if (pr) {
  console.log('Checking title and proposed merge message');
  const proposed = pr.title + '\n\n' + (pr.body ?? '');
  const ids = await validate(proposed, {candidate: true});
  for (const id of refs) {
    if (!ids.includes(id)) throw new Error('Missing Refs #' + id + ' in the proposed merge footer');
  }
}
