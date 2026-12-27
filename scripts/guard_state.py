"""Run by commit-state.sh after each rebase onto origin/main, before the push.

The rebase uses -X theirs, so a job's copy of an episode wins conflicts. A generate run holds episodes for up to
90 minutes; if one was posted meanwhile (2026-12-27: approved from an older card while a redo ran), its stale copy
erased the publish record and put it back in review, where the next Approve would post it twice.

So: for every episode file this commit changes, if origin/main had it posting or posted and the commit would move it
back, keep origin's version. Prints the ids it kept; amending the commit is left to the shell script."""
import json, subprocess, sys

LIVE = ("publishing", "published")


def _show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def main(base="HEAD~1"):
    changed = subprocess.run(["git", "diff", "--name-only", base, "HEAD", "--", "state/episodes"],
                             capture_output=True, text=True, check=True).stdout.split()
    kept = []
    for path in changed:
        if not path.endswith(".json") or "/._" in path:
            continue
        theirs, ours = _show(base, path), _show("HEAD", path)
        if theirs and ours and theirs.get("status") in LIVE and ours.get("status") not in LIVE:
            subprocess.run(["git", "checkout", base, "--", path], check=True)
            kept.append(path)
    for path in kept:
        print(f"kept the posted copy of {path}")
    return kept


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:]) is not None else 1)
