"""Generate one public change entry per non-merge commit."""
from pathlib import Path
import re
import subprocess
import sys

SECTIONS = {
    "breaking": "Breaking Changes", "security": "Security Fixes", "fix": "Bugfixes",
    "feat": "Features", "deps": "Dependencies", "refactor": "Refactoring",
    "build": "Build and Packaging", "ci": "Continuous Integration",
    "test": "Tests", "docs": "Documentation", "chore": "Maintenance",
}
LEGACY = {
    "730dc4de67d60adf88568da406ec47e228156c36": "ci: add the Maven workflow",
    "6293642acfc1c6b5e41654dd2cc073a7396f8d6d": "docs: display the upstream build badge",
    "157f33296235e831e8aa1bf38c478b2571397221": "docs: disable the upstream badge in this fork",
    "b6d9c14e9bb2a9dfcf2198ddc989bd4aa4bfdf1c": "fix: remove automatic web listener registration upstream",
    "4d8e2789a4661ee59531490878a4d95c8de25ea7": "fix: remove automatic web listener registration in the fork",
    "0913609782227a4924c7b06b83cbbce5de15c914": "build!: change the Maven group to com.iqdoq\n\nBREAKING CHANGE: replace com.kgs-software with com.iqdoq in dependency coordinates.",
    "3319bd74bcf9f3ee8f5f7d166d84e240498bdfa9": "test: skip the AtomPub compatibility assertions",
    "cd2ef36e031dc8089d20a5a83659681e1949435b": "security: update CXF to 4.0.5 in the untagged 1.2.3 changes",
    "2bccc5a136ebfd8ac669d13367f4bbbfa6202e58": "docs: clarify the JDK 17 minimum",
    "94d8eabb5dae0991ad5b0fb0cfe78c5d53f326a2": "chore: ignore local agent overrides",
    "9ae94f2181b1de26cce976673d03c1e1e4893427": "docs: document fork maintenance and contribution rules",
    "4e06830e55409d48fa2dbe1a320b3f86f2163d16": "ci: test both JDKs and review dependencies and Java source",
    "4e551834e445f5612a6b274c317aa23e6cdd91b1": "ci: install reactor artifacts before archetype integration tests",
    "9c20e406e02cc935361a86c98cf6fdad13255716": "build: stage and attest Maven releases",
    "22e3dc97b1b2b129b8137f6b1c4c163d92696740": "test: verify coordinates, the parent digest and rejection cases",
    "ba0a04f76d26d51d3af5869d090edc360bb6d30b": "fix: preserve XML 1.0 text in SOAP fault messages",
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version(tag):
    if not re.fullmatch(r"v?\d+\.\d+\.\d+", tag):
        raise ValueError("Expected a stable version tag")
    return tuple(map(int, tag.removeprefix("v").split(".")))


def previous(tags, tag):
    stable = [t for t in tags if re.fullmatch(r"v?\d+\.\d+\.\d+", t) and version(t) < version(tag)]
    return max(stable, key=version, default=None)


def classify(message):
    header = message.splitlines()[0]
    match = re.fullmatch(r"([a-z]+)(?:\(([^)]+)\))?(!)?: (.+)", header)
    if not match or match[1] not in SECTIONS:
        raise ValueError("Unclassified commit")
    kind, scope, breaking, summary = match.groups()
    detail = re.search(r"^BREAKING CHANGE: (.+(?:\n[ \t]+.+)*)", message, re.M)
    if breaking or detail:
        if not detail:
            raise ValueError("Missing migration instructions")
        kind = "breaking"
        summary += " — " + " ".join(detail[1].split())
    if scope:
        summary = f"**{scope}** — {summary}"
    return kind, summary


def generate(tag, head):
    version(tag)
    base = previous(git("tag", "--merged", head).splitlines(), tag)
    span = f"{base}..{head}" if base else head
    commits = []
    for line in git("rev-list", "--reverse", "--parents", span).splitlines():
        sha, *parents = line.split()
        if len(parents) == 2 and not git("show", "--format=", "--remerge-diff", "--name-only", sha):
            continue
        commits.append(sha)
    if not commits:
        raise ValueError("Empty release range")
    groups = {key: [] for key in SECTIONS}
    for sha in commits:
        message = LEGACY.get(sha) or git("show", "-s", "--format=%B", sha)
        try:
            kind, summary = classify(message)
        except ValueError as error:
            raise ValueError(f"{sha}: {error}") from error
        groups[kind].append(f"- {summary} ([{sha[:8]}](https://github.com/iqdoq/chemistry-opencmis/commit/{sha}))")
    title = f"Changes since {base}" if base else "Changes since project creation"
    lines = [f"## {title}", ""]
    for key, items in groups.items():
        if items:
            lines.extend([f"### {SECTIONS[key]}", "", *items, ""])
    return "\n".join(lines)


if __name__ == "__main__":
    tag = sys.argv[1]
    changes = generate(tag, "HEAD")
    highlights = Path(f"releases/{tag}.md")
    intro = (f"# OpenCMIS {tag}\n\nIQDoQ maintains this fork of Apache Chemistry OpenCMIS "
             "via kgs-software/chemistry-opencmis. This release is independent of the Apache Software Foundation.")
    if highlights.exists():
        text = re.sub(r"^# [^\n]+\n+", "", highlights.read_text()).strip()
        intro += "\n\n" + text
    Path("out/notes.md").write_text(intro + "\n\n" + changes)
