from .node import Node


class SortedList:
    """A simple sorted singly-linked list implementation.

    Public API closely matches the previous implementation: accepts an optional
    `key` callable in the constructor and exposes `add`, `extend`, `to_list`,
    `__len__`, `__iter__`, `__getitem__`, `pop`, and `clear`.

    Internally uses nodes with attributes `nextNode` and maintains `headNode`,
    `currentNode` and `length` as requested.
    """

    def __init__(self, iterable = None, key = None):
        self._key = key or (lambda x: x)
        self.headNode: Node | None = None
        self.currentNode: Node | None = None
        self.length = 0
        if iterable:
            self.extend(iterable)

    # helper
    def _make_node(self, item):
        node = Node()
        node.item = item
        node._sort_key = self._key(item)
        node.nextNode = None
        return node

    # insertion logic
    def insert(self, newNode):
        key = newNode._sort_key

        # Empty list or insert at head
        if self.headNode is None or key < self.headNode._sort_key:
            newNode.nextNode = self.headNode
            self.headNode = newNode
            self.length += 1
            return

        # Walk until we find the insertion point
        prev = self.headNode
        cur = prev.nextNode
        while cur is not None and cur._sort_key <= key:
            prev, cur = cur, cur.nextNode

        # Insert between prev and cur
        prev.nextNode = newNode
        newNode.nextNode = cur
        self.length += 1


    # Public Methods
    def add(self, item):
        self.insert(self._make_node(item))

    def extend(self, items):
        for item in items:
            self.add(item)

    def to_list(self):
        result = []
        cur = self.headNode
        while cur:
            result.append(cur.item)
            cur = cur.nextNode
        return result

    # Python protocol methods
    def __len__(self):
        return self.length

    def __iter__(self):
        cur = self.headNode
        while cur:
            yield cur.item
            cur = cur.nextNode

    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return self.to_list()[idx]

        # handle negative index
        if idx < 0:
            idx += self.length

        if idx < 0 or idx >= self.length:
            raise IndexError("list index out of range")

        cur = self.headNode
        for _ in range(idx):
            cur = cur.nextNode
        return cur.item

    def pop(self, idx=-1):
        if self.length == 0:
            raise IndexError("pop from empty SortedList")

        # normalize negative index
        if idx < 0:
            idx += self.length
        if idx < 0 or idx >= self.length:
            raise IndexError("pop index out of range")

        # pop head
        if idx == 0:
            node = self.headNode
            self.headNode = node.nextNode
            self.length -= 1
            return node.item

        # walk to (idx-1)
        prev = self.headNode
        for _ in range(idx - 1):
            prev = prev.nextNode

        node = prev.nextNode
        prev.nextNode = node.nextNode
        self.length -= 1
        return node.item

    def clear(self):
        self.headNode = None
        self.currentNode = None
        self.length = 0