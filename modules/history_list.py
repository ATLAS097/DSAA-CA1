from modules.node import Node
from modules.history_entry import HistoryEntry

class HistoryList:
    """Class implementing a singly linked list of HistoryEntry objects, sorted by a key.

    Behavior:
    - Supports insertion in sorted order (stable).
    - Supports changing sort key and rebuilding the list.
    """
    def __init__(self, key=None):
        # default sort key: timestamp (chronological)
        self._key = key or (lambda p: p.timestamp)
        self._head: Node | None = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self):
        curr = self._head
        # Iterate through the linked list
        while curr:
            yield curr.data
            curr = curr.nextNode

    def is_empty(self) -> bool:
        return self._head is None

    def clear(self):
        self._head = None
        self._size = 0

    def set_key(self, key):
        # Change sort key; rebuilds the list preserving sorted order.
        items = list(self)
        self._key = key
        self.clear()
        for item in items:
            self.add(item)

    def add(self, entry: HistoryEntry):
        # Insert entry in sorted position (stable).
        node = Node()
        node.data = entry
        k = self._key(entry)

        # empty or head insert
        if self._head is None or self._key(getattr(self._head, "data")) > k:
            node.nextNode = self._head
            self._head = node
            self._size += 1
            return

        # insert in middle or end
        prev = None
        curr = self._head
        while curr and self._key(getattr(curr, "data")) <= k:
            prev = curr
            curr = curr.nextNode
        prev.nextNode = node
        node.nextNode = curr
        self._size += 1

    def find(self, action):
        # Find first entry with matching action; returns None if not found.
        a = action.strip()
        curr = self._head
        while curr:
            if getattr(curr, "data").action == a:
                return curr.data
            curr = curr.nextNode
        return None

    def remove_by_timestamp(self, timestamp):
        # remove entry by timestamp; returns True if removed, False if not found
        prev = None
        curr = self._head
        while curr:
            if getattr(curr, "data").timestamp == timestamp:
                if prev is None:
                    self._head = curr.nextNode
                else:
                    prev.nextNode = curr.nextNode
                self._size -= 1
                return True
            prev = curr
            curr = curr.nextNode
        return False

    def remove_oldest(self) -> bool:
        # remove head (oldest if sorted by timestamp)
        if self._head is None:
            return False
        self._head = self._head.nextNode
        self._size -= 1
        return True