class MinHeap:
    """A custom min-heap implementation with optional key function.

    Behaviour:
    - Maintains the smallest element at the root
    - Supports efficient insertion and extraction of the minimum element
    - Allows custom key function for comparison

    """
    ### How Min-Heap Works
    # A min-heap is a binary tree where the root node is the smallest element.
    # Each parent node is less than or equal to its child nodes.
    # Each child node is greater than or equal to its parent node.
    # Example structure:
    #                          1  <-- root
    #                        /   \
    #                       3     5 <-- parent nodes
    #                      / \   / \
    #                     4   8 6   7  <-- child nodes
    # How it is stored in a list:
    # [1, 3, 5, 4, 8, 6, 7]
    
    def __init__(self, key=None):
        # Internal storage
        self._heap = []
        self._key = key or (lambda x: x)
    
    def __len__(self):
        return len(self._heap)
    
    def _parent(self, idx):
        # Return the parent index of the given index.
        return (idx - 1) // 2
    
    def _left_child(self, idx):
        # Return the left child index of the given index.
        return 2 * idx + 1
    
    def _right_child(self, idx):
        # Return the right child index of the given index.
        return 2 * idx + 2
    
    def _swap(self, i, j):
        # Swap two elements in the heap.
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, idx):
        # Move an element up the heap to maintain heap property.
        # Check if the current element is smaller than its parent.
        # And swap if current element is smaller.
        while idx > 0:
            parent_idx = self._parent(idx)
            # If current element is smaller than parent, swap
            if self._key(self._heap[idx]) < self._key(self._heap[parent_idx]):
                self._swap(idx, parent_idx)
                idx = parent_idx
            else:
                break
    
    def _sift_down(self, idx):
        # Move an element down the heap to maintain heap property.
        # Compare the current element with its children
        # and swap with the smaller child if necessary.
        size = len(self._heap)
        
        while True:
            smallest = idx
            left = self._left_child(idx)
            right = self._right_child(idx)
            
            # Check if left child is smaller
            if left < size and self._key(self._heap[left]) < self._key(self._heap[smallest]):
                smallest = left
            
            # Check if right child is smaller
            if right < size and self._key(self._heap[right]) < self._key(self._heap[smallest]):
                smallest = right
            
            # If smallest is not current node, swap and continue
            if smallest != idx:
                self._swap(idx, smallest)
                idx = smallest
            else:
                break
    
    def add(self, item):
        # Add a new element to the heap.
        self._heap.append(item)
        self._sift_up(len(self._heap) - 1)
    
    def peek_min(self):
        # Return the minimum element without removing it.
        if not self._heap:
            raise IndexError("peek from empty heap")
        return self._heap[0]
    
    def extract_min(self):
        # Remove and return the minimum element from the heap.
        if not self._heap:
            raise IndexError("extract from empty heap")
        
        if len(self._heap) == 1:
            return self._heap.pop()
        
        # Store the minimum value
        min_val = self._heap[0]
        
        # Move the last element to the root and sift down
        self._heap[0] = self._heap.pop()
        self._sift_down(0)
        
        return min_val
    
    def to_sorted_list(self):
        # Return a sorted list of all elements in the heap.
        result = []
        while self._heap:
            result.append(self.extract_min())
        return result
    
    def is_empty(self):
        # Check if the heap is empty.
        return len(self._heap) == 0
    
    def clear(self):
        # Remove all elements from the heap.
        self._heap.clear()
