"""Run deterministic file access fault tests with the native Blood toolchain."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent.parent


def main():
    bundled = (ROOT / ".local" / "bin" / "blood", ROOT / ".local" / "toolchain" / "blood")
    compiler = os.environ.get("BLOOD") or next(
        (str(path) for path in bundled if path.is_file()), "blood"
    )
    if Path(compiler).is_file():
        compiler = str(Path(compiler).resolve())
    with tempfile.TemporaryDirectory(prefix="blood-positioned-tests-") as directory:
        workspace = Path(directory)
        for path in [*ROOT.glob("*.blood"), ROOT / "package.lock"]:
            shutil.copyfile(path, workspace / path.name)
        for name in ("engine", "storage", "examples"):
            shutil.copytree(
                ROOT / name, workspace / name, ignore=shutil.ignore_patterns(".DS_Store")
            )
        shutil.copyfile(
            ROOT / "tests" / "positioned_native.blood.fixture",
            workspace / "engine" / "file_position_tests.blood",
        )
        shutil.copyfile(
            ROOT / "tests" / "positioned_storage.blood.fixture",
            workspace / "storage" / "column_position_tests.blood",
        )
        shutil.copyfile(
            ROOT / "tests" / "patch_native.blood.fixture",
            workspace / "engine" / "patch_file_tests.blood",
        )
        shutil.copyfile(
            ROOT / "tests" / "journal_native.blood.fixture",
            workspace / "engine" / "rollback_file_tests.blood",
        )
        subprocess.run(
            [
                compiler, "--frozen", "test", "--engine", "native",
                "-k", "positioned reads", "-k", "fsync writes", "-k", "page publisher", "-k", "rollback journal",
            ],
            cwd=workspace,
            check=True,
        )


if __name__ == "__main__":
    main()
