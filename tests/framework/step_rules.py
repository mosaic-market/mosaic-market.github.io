"""Checks, before a run, that every test is one numbered list of steps.

It reads the code of the collected tests and never runs them. The rules are in CLAUDE.md,
"Rules for API and browser tests".
"""

from __future__ import annotations

import ast
import inspect
import textwrap
from collections.abc import Callable

VERIFICATION_STARTS = ("Verify that ", "Assert that ")


def _step_call(statement: ast.stmt) -> ast.Call | None:
    """The `step(...)` call of a `with step(...):` block, or None for any other line."""
    if not isinstance(statement, ast.With) or len(statement.items) != 1:
        return None
    call = statement.items[0].context_expr
    is_step = isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "step"
    return call if is_step and len(call.args) == 2 else None


def _title(call: ast.Call) -> str:
    """The step's title as typed in the test."""
    return ast.unparse(call.args[1]).removeprefix("f")[1:-1]


def _is_check(node: ast.AST) -> bool:
    """Whether this is an `assert`, an `expect(...)` or a page object's `expect_...()`."""
    if isinstance(node, ast.Assert):
        return True
    if not isinstance(node, ast.Call):
        return False
    name = getattr(node.func, "id", getattr(node.func, "attr", ""))
    return name == "expect" or name.startswith("expect_")


def problems_in(test: Callable) -> list[str]:
    """What breaks the rules for steps in one test; empty when nothing does."""
    body = ast.parse(textwrap.dedent(inspect.getsource(test))).body[0].body
    lines = body[1:] if ast.get_docstring(ast.Module(body, [])) else body
    problems = []
    number, verifies = 0, False
    for line in lines:
        call = _step_call(line)
        if call is None:
            problems.append(f'"{ast.unparse(line).splitlines()[0]}" is outside a numbered step')
            continue
        number += 1
        title = _title(call)
        typed = ast.unparse(call.args[0])
        verifies = title.startswith(VERIFICATION_STARTS)
        checks = any(_is_check(node) for part in line.body for node in ast.walk(part))
        if typed != str(number):
            problems.append(f'step {typed} "{title}" should have number {number}')
        if checks and not verifies:
            problems.append(f'step {typed} "{title}" has a check, which needs its own "Verify that" step')
        if verifies and not checks:
            problems.append(f'step {typed} "{title}" checks nothing')
    if not verifies:
        problems.append('the last step is not a "Verify that" step')
    return problems
