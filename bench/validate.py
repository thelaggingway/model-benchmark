"""Task validation: confirm each executable task's ground truth actually works.

For every executable task that carries a `reference` solution, this:
  1. runs the task's `setup` (if any) in a fresh workdir,
  2. runs `test_command` BEFORE applying the reference — for seeded debugging
     tasks this must FAIL (proving the test is not vacuous),
  3. applies `reference_files` / `reference_fixes`,
  4. runs `test_command` again — this must PASS.

Use it after adding/editing tasks:  bench validate
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .schema import Task

_ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
_TIMEOUT = 120


@dataclass
class TaskValidation:
    task_id: str
    has_reference: bool
    pre_test_passed: bool | None   # test before reference (None if not applicable)
    post_test_passed: bool | None  # test after reference
    valid: bool
    detail: str = ""


def _run(cmd: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, shell=True, cwd=str(cwd), capture_output=True,
                          text=True, timeout=_TIMEOUT, env=_ENV)


def _clear_pycache(workdir: Path) -> None:
    for pycache in workdir.rglob("__pycache__"):
        shutil.rmtree(pycache, ignore_errors=True)


def validate_task(task: Task) -> TaskValidation:
    gt = task.ground_truth
    if gt.kind != "executable":
        return TaskValidation(task.id, False, None, None, True, "non-executable; skipped")

    has_ref = bool(gt.reference_files or gt.reference_fixes)
    if not has_ref:
        return TaskValidation(task.id, False, None, None, True,
                              "no reference solution; skipped (add reference_files/reference_fixes to validate)")

    workdir = Path(tempfile.mkdtemp(prefix=f"validate_{task.id}_"))
    try:
        # 1. setup
        for s in gt.setup:
            try:
                _run(s, workdir)
            except Exception as e:  # noqa: BLE001
                return TaskValidation(task.id, True, None, None, False, f"setup failed: {e}")

        # 2. pre-test (before reference) — should fail for seeded debug tasks
        pre_passed = None
        try:
            _clear_pycache(workdir)
            r = _run(gt.test_command, workdir)
            pre_passed = (r.returncode == 0)
        except Exception as e:  # noqa: BLE001
            return TaskValidation(task.id, True, None, None, False, f"pre-test error: {e}")

        # 3. apply reference
        try:
            for fname, content in gt.reference_files.items():
                (workdir / fname).parent.mkdir(parents=True, exist_ok=True)
                (workdir / fname).write_text(content)
            for fix in gt.reference_fixes:
                _run(fix, workdir)
        except Exception as e:  # noqa: BLE001
            return TaskValidation(task.id, True, pre_passed, None, False, f"reference apply failed: {e}")

        # 4. post-test (after reference) — must pass
        try:
            _clear_pycache(workdir)
            r = _run(gt.test_command, workdir)
            post_passed = (r.returncode == 0)
            detail = "" if post_passed else f"test failed after reference:\n{r.stderr[-400:]}"
        except Exception as e:  # noqa: BLE001
            return TaskValidation(task.id, True, pre_passed, None, False, f"post-test error: {e}")
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    valid = post_passed
    # For tasks that seed files (have setup), the pre-test should fail (non-vacuous).
    if gt.setup and pre_passed:
        valid = False
        detail = (detail + "\n" if detail else "") + "WARNING: test passed BEFORE the fix (vacuous task?)"
    return TaskValidation(task.id, True, pre_passed, post_passed, valid, detail)


def validate_all(tasks: list[Task]) -> list[TaskValidation]:
    return [validate_task(t) for t in tasks if t.ground_truth.kind == "executable"]