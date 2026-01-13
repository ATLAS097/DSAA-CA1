from datetime import datetime

class HistoryEntry:
    # history entry representing an action with details and timestamp

    # Slots to save memory and faster attribute access
    __slots__ = ("action", "details", "timestamp")

    def __init__(self, action: str, details: str = "", timestamp: str = ""):
        self.action = (action or "").strip()
        self.details = (details or "").strip()
        self.timestamp = timestamp or datetime.now().isoformat(timespec="seconds")

    def __lt__(self, other: "HistoryEntry") -> bool:
        # default ordering by timestamp (older first)
        return self.timestamp < other.timestamp

    def to_dict(self):
        return {
            "action": self.action,
            "details": self.details,
            "timestamp": self.timestamp,
        }

    @staticmethod
    def from_dict(data: dict):
        return HistoryEntry(
            data.get("action", ""),
            data.get("details", ""),
            data.get("timestamp")
        )