"""Build a copy of the mod for Ren'Py older than 8.1, which ignores _ren.py files.

    python make_legacy.py <mod_folder> <output_folder>

Each foo_ren.py becomes foo_ren.rpy. The original folder is not changed.
Run again after every mod update.
"""
import io
import os
import shutil
import sys

SKIP = {".git", ".github", ".gitignore", "game-chapters", "tests", "tools", "docs", "__pycache__", "cfg", "debug.txt", "release.sh"}


def convert(source):
    """Return the Ren'Py script embedded in the text of a _ren.py file."""
    out, indent, header = [], None, False
    for line in source.split("\n"):
        if header:
            if line == '"""':
                header = False
                continue
            out.append(line)
            if line.strip():
                base = len(line) - len(line.lstrip())
                indent = " " * (base + 4 if line.rstrip().endswith(":") else base)
        elif line.startswith('"""renpy'):
            header = True
        elif indent is not None:
            # Anything before the first block is editor-only and dropped.
            out.append(indent + line if line.strip() else "")
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = (os.path.abspath(p) for p in sys.argv[1:])
    if os.path.exists(dst):
        sys.exit("Output folder already exists, delete it first: " + dst)
    if (dst + os.sep).startswith(src + os.sep):
        sys.exit("The output folder must be outside the mod folder.")
    shutil.copytree(src, dst, ignore=lambda d, names: [
        n for n in names if n in SKIP or n.endswith((".md", ".patch", ".rpyc", ".rpymc"))])
    count = 0
    for folder, _, names in os.walk(dst):
        for name in names:
            if name.endswith("_ren.py"):
                path = os.path.join(folder, name)
                with io.open(path, encoding="utf-8-sig") as f:
                    text = convert(f.read())
                with io.open(path[:-3] + ".rpy", "w", encoding="utf-8") as f:
                    f.write(text)
                os.remove(path)
                count += 1
    print("Converted {} files into {}".format(count, dst))


if __name__ == "__main__":
    main()
