"""Steps for the Allure report.

A test is one numbered list of steps: `with step(1, "Sign in as anna"):`. A step either does
something or verifies something. `@action` names a page object, client or flow action once,
where it is defined; its calls appear without a number under the step that made them.
`tests/framework/step_rules.py` checks the numbers before a run.
"""

from __future__ import annotations

import functools
import inspect
from collections.abc import Callable

import allure


def _readable(value: object) -> object:
    """A list of things as words; anything else as it is."""
    return ", ".join(str(item) for item in value) if isinstance(value, (list, tuple)) else value


def action(title: str) -> Callable:
    """Shows each call of a method as an unnumbered step. The title may use its arguments,
    as in `@action("Add {product} to the cart")`. Never put a password in a title."""

    def name_the_method(method: Callable) -> Callable:
        """Wraps the method in a step."""
        signature = inspect.signature(method)

        @functools.wraps(method)
        def run_as_a_step(*args, **kwargs):
            """Fills in the title and runs the method."""
            __tracebackhide__ = True
            call = signature.bind(*args, **kwargs)
            call.apply_defaults()
            values = {name: _readable(value) for name, value in call.arguments.items()}
            with allure.step(title.format(**values)):
                return method(*args, **kwargs)

        return run_as_a_step

    return name_the_method


def step(number: int, title: str):
    """One numbered step of a test. A verification has a step of its own, after the action it
    checks: `with step(2, "Verify that the cart is empty"):`."""
    return allure.step(f"Step {number}. {title}")
