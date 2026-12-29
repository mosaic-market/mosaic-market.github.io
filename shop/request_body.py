"""Reads what a request sends."""

from __future__ import annotations

from starlette.requests import Request


async def json_body(request: Request) -> dict:
    """The JSON object a request sends. Anything else counts as an empty one."""
    try:
        data = await request.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}
