"""The errors a shopper can cause, each with the HTTP status the shop answers with."""

from __future__ import annotations


class ShopError(Exception):
    """A request the shop refuses. Its text is shown to the shopper."""

    status = 400


class BadRequest(ShopError):
    """The request is incomplete or has a value the shop does not accept."""

    status = 400


class Unauthorized(ShopError):
    """The shopper is not signed in, or the sign-in details are wrong."""

    status = 401


class NotFound(ShopError):
    """There is no such thing for this shopper."""

    status = 404


class Forbidden(ShopError):
    """The shopper is known but not allowed in."""

    status = 403


class Conflict(ShopError):
    """The request does not fit the current state, such as cancelling a shipped order."""

    status = 409
