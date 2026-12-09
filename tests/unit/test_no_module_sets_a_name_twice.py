from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _names(target: ast.AST) -> list[str]:
    return [node.id for node in ast.walk(target) if isinstance(node, ast.Name)]


def set_twice(source: str) -> list[tuple[str, int, int]]:
    seen: dict[str, int] = {}
    found = []
    for node in ast.parse(source).body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            names = [name for target in targets for name in _names(target)]
            read = {child.id for child in ast.walk(node.value) if isinstance(child, ast.Name)} \
                if node.value is not None else set()
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names, read = [node.name], set()
        else:
            continue
        for name in names:
            if name in seen and name not in read:
                found.append((name, seen[name], node.lineno))
            seen[name] = node.lineno
    return found


def test_a_name_set_again_at_a_module_s_top_is_named_as_a_fault():
    assert set_twice("A = (1,)\nA = A + (2,)\n") == [], "a name built up from itself is one name growing"
    assert set_twice("RUN_AGAIN = ('moves',)\nRUN_AGAIN = 'run again'\n") == [("RUN_AGAIN", 1, 2)]
    assert set_twice("def f():\n    return 1\nf = 2\n") == [("f", 1, 3)]


def test_no_module_of_the_tree_sets_a_name_its_top_already_holds():
    found = {}
    for path in sorted([*ROOT.joinpath("graph_scale_dynamics").rglob("*.py"), *ROOT.joinpath("tools").glob("*.py"),
                        ROOT / "main.py"]):
        twice = set_twice(path.read_text(encoding="utf-8"))
        if twice:
            found[str(path.relative_to(ROOT))] = twice
    assert not found, (f"a module's top sets a name it already holds, the first value lost to every reader of it: "
                       f"{found}")
