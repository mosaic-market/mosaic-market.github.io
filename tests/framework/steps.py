"""Named steps for the Allure report.

`@step` names an action once, where it is defined, so every test that uses it reads as a list
of steps in the report. `check` names what a test expects at that point.
"""

from __future__ import annotations

import functools
import inspect
from collections.abc import Callable

import allure


def _readable(value: object) -> object:
    """A list of things as words; anything else as it is."""
    return ", ".join(str(item) for item in value) if isinstance(value, (list, tuple)) else value


def step(title: str) -> Callable:
    """Shows each call of the action as a step. The title may use the action's arguments,
    as in `@step("Add {product} to the cart")`. Never put a password in a title."""

    def name_the_action(action: Callable) -> Callable:
        """Wraps the action in a step."""
        signature = inspect.signature(action)

        @functools.wraps(action)
        def run_as_a_step(*args, **kwargs):
            """Fills in the title and runs the action."""
            __tracebackhide__ = True
            call = signature.bind(*args, **kwargs)
            call.apply_defaults()
            values = {name: _readable(value) for name, value in call.arguments.items()}
            with allure.step(title.format(**values)):
                return action(*args, **kwargs)

        return run_as_a_step

    return name_the_action


def check(expectation: str):
    """A step for the checks inside the `with` block: `with check("the cart is empty"):`."""
    return allure.step(f"Check that {expectation}")
