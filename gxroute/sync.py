"""Merge a new upstream stable release without executing the incoming tree."""

import json
import os
from pathlib import Path
import re
import subprocess


UPSTREAM = "clash-verge-rev/clash-verge-rev"
FORK = "GX-Swjtu/GxRoute"
BRANCH = "refs/heads/gxroute"
VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{path}"]))


def report(message):
    print(message)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        print(message, file=summary)


def output(key, value):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as outputs:
        print(f"{key}={value}", file=outputs)


def number(version):
    if not re.fullmatch(VERSION, version):
        raise ValueError("Expected a stable X.Y.Z version")
    return tuple(map(int, version.split(".")))


def app_version(ref):
    return json.loads(git("show", f"{ref}:src-tauri/tauri.conf.json"))["version"]


def conflict(marker, tag, paths):
    message = (
        f"## Manual merge required for {tag}\n\n"
        "No branch or tag was pushed. Resolve the following paths on **gxroute**, "
        "push the resolution, then run **Sync upstream stable release** again.\n\n"
        + "\n".join(f"    {json.dumps(path, ensure_ascii=False)}" for path in paths)
    )
    report(message)
    (Path(os.environ["RUNNER_TEMP"]) / "conflict.md").write_text(message, encoding="utf-8")
    output("conflict", marker)
    print(f"::error title=Upstream merge conflict::Resolve {tag} on gxroute. See the job summary.")
    raise SystemExit(1)


def merged_commit(base, target, tag, marker):
    # Keep the checked-out script and the worktree untouched throughout the merge.
    result = subprocess.run(
        ["git", "merge-tree", "--write-tree", "--name-only", "-z", base, target],
        stdout=subprocess.PIPE, encoding="utf-8", errors="replace",
    )
    if result.returncode not in (0, 1):
        result.check_returncode()
    tree, *paths = result.stdout.split("\0\0", 1)[0].rstrip("\0").split("\0")
    if result.returncode and not paths:
        raise RuntimeError("Git could not identify the conflicting paths")
    protected = git("diff", "--no-renames", "--name-only", base, tree, "--",
                    "gxroute", ".github/workflows/gxroute*.yml").splitlines()
    conflicts = [p for p in paths if not p.startswith(".github/workflows/")]
    if conflicts or protected:
        conflict(marker, tag, sorted(set(conflicts + protected)))

    # Only the fork owner updates Actions definitions. Keep the fork's workflow tree.
    git("read-tree", tree)
    git("restore", "--source", base, "--staged", "--", ".github/workflows")
    tree = git("write-tree")
    if app_version(tree) != tag[1:]:
        raise RuntimeError("Merged application version does not match the stable release")
    return git("-c", "user.name=github-actions[bot]",
               "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
               "commit-tree", tree, "-p", base, "-p", target, "-m",
               f"chore(upstream): merge {tag} into gxroute [gxroute-release]")


def main():
    release = api(f"{UPSTREAM}/releases/latest")
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch("v" + VERSION, tag):
        report("No eligible upstream stable release.")
        return
    latest = api(f"{FORK}/releases/latest")["tag_name"]
    if not latest.startswith("gxroute-v"):
        raise RuntimeError("Unexpected GxRoute release channel")
    preview = os.environ.get("DRY_RUN") == "true"
    version = number(tag[1:])
    published = number(latest.removeprefix("gxroute-v"))
    report(f"Upstream **{tag}** · GxRoute **{latest}**\n")
    if version < published or (version == published and not preview):
        report("Already up to date.")
        return

    release_tag = f"gxroute-{tag}"
    ref = f"refs/tags/{release_tag}"
    if git("ls-remote", "--refs", "origin", ref) and not preview:
        report(f"**{release_tag}** already exists. Check its original run and retry failed jobs there.")
        return
    base = git("rev-parse", "HEAD")
    if git("rev-parse", "--is-shallow-repository") == "true":
        git("fetch", "--no-tags", "--unshallow", "origin", BRANCH)
    git("fetch", "--no-tags", f"https://github.com/{UPSTREAM}.git", f"refs/tags/{tag}")
    target = git("rev-parse", "FETCH_HEAD^{commit}")
    if app_version(target) != tag[1:]:
        raise RuntimeError("Upstream tag and application version differ")

    marker = f"gxroute-conflict-{base}-{target}"
    if os.environ["GITHUB_EVENT_NAME"] == "schedule" and os.environ["GITHUB_RUN_ATTEMPT"] == "1":
        history = api(f"{FORK}/actions/artifacts?name={marker}&per_page=1")
        if history["artifacts"] and not history["artifacts"][0]["expired"]:
            run = history["artifacts"][0]["workflow_run"]["id"]
            report(f"[Unresolved conflict](https://github.com/{FORK}/actions/runs/{run}) for {tag}.")
            return
    current = number(app_version(base))
    if git("merge-base", base, target) == target:
        if current != version:
            raise RuntimeError("The merged release does not match the branch version")
        commit = base
    elif current < version:
        commit = merged_commit(base, target, tag, marker)
    else:
        raise RuntimeError("Refusing to replace a different release at the same or a newer version")

    if preview:
        report(f"Dry run passed for **{release_tag}**. Nothing was pushed.")
        return
    if git("ls-remote", "--refs", "origin", BRANCH).split()[0] != base:
        raise RuntimeError("The branch changed during synchronization. Start a new run.")
    git("push", "--atomic", "--no-follow-tags", "origin", f"{commit}:{BRANCH}", f"{commit}:{ref}")
    output("sha", commit)
    output("tag", release_tag)
    report(f"Building [{release_tag}](https://github.com/{FORK}/tree/{release_tag}) at {commit}.")


if __name__ == "__main__":
    main()
