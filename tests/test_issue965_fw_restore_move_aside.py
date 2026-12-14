#
#   test_issue965_fw_restore_move_aside.py
#
#   Offline regression for issue #965: restore_project must move an
#   existing project folder aside by default instead of shutil.rmtree.
#
#   Platform: Python (no FieldWorks required)
#
#   Copyright 2026
#

import importlib.util
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
_fw_restore_path = REPO_ROOT / "scripts" / "fw_restore.py"
_spec = importlib.util.spec_from_file_location("fw_restore", _fw_restore_path)
_fw_restore = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fw_restore)
restore_project = _fw_restore.restore_project


def _make_fwbackup_zip(path: Path, fwdata_name: str, payload: bytes = b"fwdata"):
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(fwdata_name, payload)


class TestIssue965RestoreMovesProjectAside:
    def test_default_moves_aside_and_preserves_extra_files(self, tmp_path):
        projects = tmp_path / "Projects"
        projects.mkdir()
        target = "Sena 3"
        target_dir = projects / target
        target_dir.mkdir()
        (target_dir / "Sena 3.fwdata").write_bytes(b"old")
        linked = target_dir / "LinkedFiles"
        linked.mkdir()
        (linked / "media.bin").write_bytes(b"keep-me")
        (target_dir / "Sena 3.bak").write_bytes(b"bak")

        backup = tmp_path / "golden.fwbackup"
        _make_fwbackup_zip(backup, "Sena 3.fwdata", b"from-backup")

        restored = restore_project(backup, projects, target, purge=False)

        assert restored == target_dir
        assert (target_dir / "Sena 3.fwdata").read_bytes() == b"from-backup"
        assert not (target_dir / "LinkedFiles").exists()

        aside_dirs = list(projects.glob(f"{target}*.pre-restore-*"))
        assert len(aside_dirs) == 1
        aside = aside_dirs[0]
        assert (aside / "LinkedFiles" / "media.bin").read_bytes() == b"keep-me"
        assert (aside / "Sena 3.bak").read_bytes() == b"bak"

    def test_purge_deletes_existing_folder(self, tmp_path):
        projects = tmp_path / "Projects"
        projects.mkdir()
        target = "Target"
        target_dir = projects / target
        target_dir.mkdir()
        (target_dir / "Target.fwdata").write_bytes(b"old")
        extra = target_dir / "Temp"
        extra.mkdir()

        backup = tmp_path / "golden.fwbackup"
        _make_fwbackup_zip(backup, "Target.fwdata", b"fresh")

        restore_project(backup, projects, target, purge=True)

        assert (target_dir / "Target.fwdata").read_bytes() == b"fresh"
        assert not extra.exists()
        assert not list(projects.glob("*.pre-restore-*"))