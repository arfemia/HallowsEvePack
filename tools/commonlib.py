"""Importing this puts CommonLib's build kit on the path, or stops the tool with one line saying what is missing.

    import commonlib  # noqa: F401
    from buildkit import persp

The kit is ziggfreed-common's tools/buildkit/, found through the family.properties of the workspace the pack lies in. A
tree under worktrees/ that holds no CommonLib of its own takes the main checkout's. The pack itself needs neither to
build or install: every file these tools write is committed.
"""
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
KEY = "repo.ziggfreed-common"


def tools():
    """CommonLib's tools/ folder."""
    missing = f"no folder above {PACK} holds a family.properties"
    for folder in PACK.parents:
        if not (folder / "family.properties").is_file():
            continue
        rows = (row.partition("=") for row in (folder / "family.properties").read_text(encoding="utf-8").splitlines())
        path = next((folder / value.strip() for key, _, value in rows if key.strip() == KEY), None)
        if path is None:
            missing = f"{folder / 'family.properties'} names no {KEY}"
        elif not path.is_dir():
            missing = f"there is no {path}"
        elif not (path / "tools" / "buildkit" / "__init__.py").is_file():
            missing = f"{path} has no tools/buildkit; bring that checkout up to date"
            break
        else:
            return path / "tools"
    sys.exit(f"This tool needs CommonLib's build kit (ziggfreed-common, tools/buildkit), which is not here: {missing}.")


sys.path.insert(0, str(tools()))
