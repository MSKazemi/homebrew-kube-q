"""Fail if anything kube-q needs, directly or indirectly, is missing or the wrong version.

The formula installs its resources without dependency resolution, so a stale pin still builds
and answers --version. `pip check` would also judge Homebrew's own site-packages, so this
walks only kube-q's dependency tree.
"""

import importlib.metadata as md
import sys

from pip._vendor.packaging.requirements import Requirement

queue, seen, problems = ["kube-q"], set(), []
while queue:
    parent = queue.pop()
    for line in md.requires(parent) or []:
        req = Requirement(line)
        if req.marker and not req.marker.evaluate({"extra": ""}):
            continue
        try:
            have = md.version(req.name)
        except md.PackageNotFoundError:
            problems.append(f"{parent} needs {req}, which is not installed")
            continue
        if not req.specifier.contains(have, prereleases=True):
            problems.append(f"{parent} needs {req}, found {have}")
        if req.name.lower() not in seen:
            seen.add(req.name.lower())
            queue.append(req.name)

if not seen and not problems:
    problems.append("kube-q declares no dependencies; nothing was checked")
for problem in problems:
    print(f"::error::{problem}")
if not problems:
    print(f"kube-q {md.version('kube-q')}: {len(seen)} dependencies satisfied")
sys.exit(1 if problems else 0)
