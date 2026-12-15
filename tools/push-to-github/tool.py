"""Commit what changed in the church's folder and push it."""

from __future__ import annotations

import subprocess

from kit import ROOT
from kit.check import PUBLIC_FOLDERS, Report, check_private


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and done.returncode != 0:
        raise SystemExit(f"git {args[0]} failed: {(done.stderr or done.stdout).strip()[-400:]}")
    return done


def run_all(job) -> dict:
    report = Report()
    for name in PUBLIC_FOLDERS:
        check_private(ROOT / name, report)
    if report.errors:
        raise SystemExit("Nothing was sent, because something private is written where the public can read it:\n  " + "\n  ".join(report.errors))
    job.mark_done()  # so that what is sent already says this step is done
    try:
        paths = [p for p in job.settings["paths"] if (ROOT / p).exists()]
        git("add", "--", *paths)
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            job.log("nothing has changed since the last push")
        else:
            sermons = job.batch
            one = sermons[0] if len(sermons) == 1 else {}
            title = one.get("title") or one.get("id") or f"{len(sermons)} sermons"
            git("commit", "-m", job.settings["message"].format(title=title, id=one.get("id", "")))
        git("pull", "--rebase", "--autostash")
        git("push")
    except BaseException:
        job.unmark()
        raise
    job.log("pushed; GitHub rebuilds the website in a few minutes")
    return {}
