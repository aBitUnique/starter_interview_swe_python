from dataclasses import dataclass
from datetime import datetime, timezone
from typing import TypedDict


class ReadingDict(TypedDict):
    time: str
    name: str
    value: float


@dataclass
class Reading:
    timestamp: int
    name: str
    value: float
    
    def to_dict(self) -> ReadingDict:
        dt = datetime.fromtimestamp(self.timestamp, tz=timezone.utc)
        return {
            "time": dt.isoformat(timespec='milliseconds').replace('+00:00', 'Z'),
            "name": self.name,
            "value": self.value
        }


# Using a list instead of dict since we need to query by time ranges
database: list[Reading] = []


def add_reading(reading: Reading) -> None:
    """Store a reading in the database."""
    database.append(reading)


def get_readings_in_range(from_ts: int, to_ts: int) -> list[Reading]:
    """Get all readings between two timestamps (inclusive)."""
    return [r for r in database if from_ts <= r.timestamp <= to_ts]


def clear_database() -> None:
    """Clear all readings - useful for testing."""
    database.clear()

