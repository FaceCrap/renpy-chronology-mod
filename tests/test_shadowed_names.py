"""Games own the store's plain names, so mod code must not rely on them."""
import ast
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILTINS = {"max", "min", "sum", "abs", "id", "any", "all", "next", "iter", "vars"}
FILES = glob.glob(os.path.join(ROOT, "*_ren.py")) + glob.glob(os.path.join(ROOT, "backend", "*.py"))


def _bad(node, local_os=False):
    if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.dump(node.test):
        return
    if isinstance(node, ast.FunctionDef):
        local_os = local_os or any(
            isinstance(n, ast.Import) and any(a.name == "os" and not a.asname for a in n.names)
            for n in ast.walk(node))
    if isinstance(node, ast.Assign) and any(
            getattr(t, "id", "") in ("_TL_MIN", "_TL_MAX") for t in node.targets):
        return
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        if node.id in BUILTINS or (node.id == "os" and not local_os):
            yield "{} at line {}".format(node.id, node.lineno)
    for child in ast.iter_child_nodes(node):
        yield from _bad(child, local_os)


def test_no_shadowable_names():
    found = []
    for path in FILES:
        with open(path, encoding="utf-8") as f:
            found += ["{}: {}".format(os.path.basename(path), hit) for hit in _bad(ast.parse(f.read()))]
    assert not found


def test_no_shadowable_calls_in_screens():
    call = re.compile(r"(?<![\w.])(max|min|sum|abs|id|any|all|next|iter|vars)\(")
    found = []
    for path in glob.glob(os.path.join(ROOT, "*.rpy")) + glob.glob(os.path.join(ROOT, "ui", "*.rpy")):
        with open(path, encoding="utf-8") as f:
            found += ["{}:{}".format(os.path.basename(path), n)
                      for n, line in enumerate(f, 1)
                      if not line.lstrip().startswith(("#", "textbutton")) and call.search(line)]
    assert not found
