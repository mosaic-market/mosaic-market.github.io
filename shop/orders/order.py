"""One order and how far it is."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime

USUAL_PATH = ("created", "paid", "shipped")
STEP_NAMES = {"created": "Placed", "paid": "Paid", "shipped": "On its way", "cancelled": "Cancelled"}


@dataclass
class Order:
    """Sheets one shopper ordered."""

    id: int
    owner: str
    items: list[dict]
    subtotal: int
    discount_code: str | None
    total: int
    status: str = "created"  # created -> paid -> shipped, or cancelled
    refunded: int = 0
    ship_to: dict | None = None  # first name, last name, postal code from checkout
    times: dict[str, str] = field(default_factory=dict)  # when the order reached each status

    def public(self) -> dict:
        """What the API shows of this order."""
        return asdict(self)

    def sheets(self) -> Counter[int]:
        """How many sheets of each pattern the order has."""
        sheets = Counter()
        for line in self.items:
            sheets[line["product_id"]] += line["qty"]
        return sheets

    @property
    def can_be_paid(self) -> bool:
        """Whether the shopper may still pay for it."""
        return self.status == "created"

    @property
    def can_be_cancelled(self) -> bool:
        """Whether the shopper may still cancel it."""
        return self.status in ("created", "paid")

    def move_to(self, status: str, now: datetime) -> None:
        """Changes the status and remembers when."""
        self.status = status
        self.times[status] = now.isoformat(timespec="seconds")

    def timeline(self) -> list[dict]:
        """The steps of the order for the shopper, with the ones already reached marked."""
        reached = [status for status in USUAL_PATH if status in self.times]
        path = (*reached, "cancelled") if self.status == "cancelled" else USUAL_PATH
        last = path.index(self.status)
        return [{"name": STEP_NAMES[status], "done": place <= last, "time": self._time_of(status)}
                for place, status in enumerate(path)]

    def _time_of(self, status: str) -> str:
        """When the order reached a status, such as "29 Dec, 10:14 UTC", or nothing."""
        if status not in self.times:
            return ""
        time = datetime.fromisoformat(self.times[status])
        return f"{time.day} {time:%b, %H:%M} UTC"
