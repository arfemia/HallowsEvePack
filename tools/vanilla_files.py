"""The game's own files that this pack's tools build from: byte copies on this machine only, never committed.

They lie under tools/seed/vanilla/ (tools/.gitignore keeps it out of git) at the paths they have in the game's
Assets.zip. Each tool that reads some knows which it needs and fetches them with its own --vendor option:

    python tools/derive_art.py --vendor <the game's Assets.zip>
    python tools/arena_markers.py --vendor <the game's Assets.zip>
"""
import zipfile


def prefab(name):
    """The Assets.zip path of one of the game's prefabs, named by its path under Server/Prefabs/."""
    return f"Server/Prefabs/{name}.prefab.json"


def folder(seed_dir):
    return seed_dir / "vanilla"


def vendor(zip_path, seed_dir, files):
    """Copies `files` (their Assets.zip paths) out of a game Assets.zip, byte for byte; returns how many."""
    with zipfile.ZipFile(zip_path) as archive:
        for rel in files:
            target = folder(seed_dir) / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(rel))
    return len(files)


def missing(seed_dir, files):
    """Those of `files` that are not vendored here."""
    return [rel for rel in files if not (folder(seed_dir) / rel).is_file()]
