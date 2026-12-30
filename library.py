#!/usr/bin/env python3
"""Checks the models in library/ and lists them in library/index.json.

    python3 library.py check FOLDER...   checks these folders only
    python3 library.py index             checks all and writes the list

Needs nothing but Python. Never runs or opens anything from a model.
"""

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent / "library"
FILES = {"model.glb": 20 * 1024 * 1024, "picture.png": 1024 * 1024, "info.json": 8 * 1024}
MOST_TRIANGLES = 300_000
ALLOWED_EXTENSIONS = {"KHR_mesh_quantization"}
LICENCES = {"For SoundValet only", "CC0 1.0", "CC BY 4.0", "CC BY-SA 4.0"}
TEXT = re.compile(r"[^\x00-\x1f\x7f<>]{1,60}")
ID = re.compile(r"[0-9A-F]{8}-[0-9A-F]{4}")


class Wrong(Exception):
    pass


def need(condition, problem):
    if not condition:
        raise Wrong(problem)


def folder_name(brand, model):
    """The folder of a model: `Jabra Elite 4 Active` is in `jabra-elite-4-active`."""
    return re.sub(r"[^a-z0-9]+", "-", f"{brand} {model}".lower()).strip("-")


def check_info(data, folder):
    try:
        info = json.loads(data)
    except ValueError as error:
        raise Wrong(f"info.json cannot be read: {error}") from None
    need(isinstance(info, dict), "info.json is not an object")
    known = {"brand", "model", "names", "ids", "by", "licence", "view"}
    need(set(info) <= known, f"info.json has unknown entries: {set(info) - known}")
    for key in ("brand", "model", "by"):
        text = info.get(key)
        need(isinstance(text, str) and TEXT.fullmatch(text), f"{key} is missing or too long")
    need(folder_name(info["brand"], info["model"]) == folder.name, "the folder has another name")
    for key, pattern in (("names", TEXT), ("ids", ID)):
        entries = info.get(key, [])
        need(isinstance(entries, list) and len(entries) <= 20, f"{key} is not a short list")
        fits = all(isinstance(entry, str) and pattern.fullmatch(entry) for entry in entries)
        need(fits, f"an entry of {key} is wrong")
    need(info.get("names") or info.get("ids"), "neither a Bluetooth name nor an id is given")
    need(info.get("licence") in LICENCES, f"the licence is none of {sorted(LICENCES)}")
    view = info.get("view", [1, 0, 0, 0])
    numbers = isinstance(view, list) and all(type(part) in (int, float) for part in view)
    need(numbers and len(view) == 4 and all(abs(part) <= 1.001 for part in view), "view is wrong")
    return info


def check_model(data):
    """Reads as much as is needed to know what is in it. The app reads it strictly."""
    need(data[:4] == b"glTF" and len(data) >= 20, "model.glb is not a GLB file")
    version, length, size, kind = struct.unpack_from("<III4s", data, 4)
    need(version == 2 and length == len(data) and kind == b"JSON", "model.glb is damaged")
    need(20 + size <= len(data), "model.glb is damaged")
    try:
        scene = json.loads(data[20 : 20 + size])
    except ValueError:
        raise Wrong("model.glb is damaged") from None
    need(isinstance(scene, dict), "model.glb is damaged")
    extensions = set(scene.get("extensionsRequired", []))
    need(extensions <= ALLOWED_EXTENSIONS, f"model.glb needs {extensions - ALLOWED_EXTENSIONS}")
    for entry in scene.get("buffers", []) + scene.get("images", []):
        need("uri" not in entry, "model.glb refers to other files")
    accessors, meshes = scene.get("accessors", []), scene.get("meshes", [])
    nodes = scene.get("nodes", [])
    triangles = 0
    for node in nodes:
        if "mesh" not in node:
            continue
        try:
            for part in meshes[node["mesh"]]["primitives"]:
                corners = part.get("indices", part["attributes"]["POSITION"])
                triangles += accessors[corners]["count"] // 3
        except (KeyError, IndexError, TypeError):
            raise Wrong("model.glb is damaged") from None
    need(0 < triangles <= MOST_TRIANGLES, f"model.glb has {triangles} triangles")
    moving = [node["name"].lower() for node in nodes if "extras" in node and "name" in node]
    return triangles, sorted({"lid", "left", "right"} & set(moving))


def check_picture(data):
    need(data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 33, "picture.png is not a PNG file")
    width, height = struct.unpack_from(">II", data, 16)
    need(16 <= width <= 1024 and 16 <= height <= 1024, f"picture.png is {width} x {height}")


def check(folder):
    """Returns the entry for the list, or raises `Wrong`."""
    need(folder.is_dir() and not folder.is_symlink(), "it is not a folder")
    need({path.name for path in folder.iterdir()} == set(FILES), f"it must hold {sorted(FILES)}")
    data = {}
    for name, most in FILES.items():
        path = folder / name
        need(path.is_file() and not path.is_symlink(), f"{name} is not a file")
        need(path.stat().st_size <= most, f"{name} is larger than {most // 1024} KB")
        data[name] = path.read_bytes()
    info = check_info(data["info.json"], folder)
    triangles, moving = check_model(data["model.glb"])
    check_picture(data["picture.png"])
    print(f"{folder.name}: fine, {triangles} triangles, moving parts: {moving or 'none'}")
    entry = {"folder": folder.name, **info}
    for name, key in (("model.glb", "glb"), ("picture.png", "picture")):
        content = data[name]
        entry[key] = {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
    return entry


def main():
    what, *names = sys.argv[1:] or [""]
    if what == "check":
        folders = [LIBRARY / name for name in names]
    elif what == "index":
        folders = sorted(path for path in LIBRARY.iterdir() if path.is_dir())
    else:
        sys.exit(__doc__)
    models, problems = [], 0
    for folder in folders:
        try:
            models.append(check(folder))
        except Wrong as wrong:
            problems += 1
            print(f"{folder.name}: {wrong}", file=sys.stderr)
    if what == "index":
        text = json.dumps({"models": models}, indent=1, ensure_ascii=False)
        (LIBRARY / "index.json").write_text(text + "\n", encoding="utf-8")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
