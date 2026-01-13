import json
import os
import sys
from pathlib import Path

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path
    
from modules.history_entry import HistoryEntry
from modules.history_list import HistoryList

class HistoryManager:
    """Class to manage application history using a singly linked list.

    Behaviour:
    - Stores history entries with action, details, and timestamp
    - Persists history to a JSON file
    - Supports adding, deleting, listing, and clearing history entries
    - Allows sorting by action name or timestamp
    
    """
    def __init__(self, storage_path: str = "history.json"):
        self.storage_path = storage_path
        # default sort by timestamp
        self._sort_mode = "time"
        self._list = HistoryList(self._key_by_timestamp)
        self._load()

    # sort keys
    @staticmethod
    def _key_by_action(p: HistoryEntry):
        # Key function for sorting by action (case-insensitive)
        return p.action.lower()

    @staticmethod
    def _key_by_timestamp(p: HistoryEntry):
        # Key function for sorting by timestamp
        return p.timestamp

    def _save(self):
        # Save history to JSON file
        data = [p.to_dict() for p in self._list]
        try:
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _load(self):
        # Load history from JSON file
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                arr = json.load(f)
            for d in arr:
                self._list.add(HistoryEntry.from_dict(d))
        except Exception as e:
            print(f"Warning: failed to load history: {e}")

    def set_sort(self, mode: str):
        # Set sort mode to 'action' or 'time' and rebuild list if changed.
        mode = mode.lower()
        if mode not in ("action", "time"):
            print("Invalid sort mode. Use 'action' or 'time'.")
            return
        if mode == self._sort_mode:
            return
        self._sort_mode = mode
        # Update the sort key function based on the selected mode
        key = self._key_by_action if mode == "action" else self._key_by_timestamp
        self._list.set_key(key)
        self._save()

    # History operations
    def add_history(self, action: str, details: str = ""):
        entry = HistoryEntry(action, details)
        # ensure stable addition: just insert by current key
        self._list.add(entry)
        self._save()
        return entry

    def delete_history_by_timestamp(self, timestamp):
        # Remove history entry by timestamp
        ok = self._list.remove_by_timestamp(timestamp)
        if ok:
            self._save()
        return ok

    def list_history(self):
        return list(self._list)

    def clear_history(self):
        self._list.clear()
        self._save()

    # UI for history manager
    def run(self):
        while True:
            print("\n=== Application History (Singly Linked List) ===")
            print(f"Sort mode: {self._sort_mode}")
            print("1) Add history entry (manual)")
            print("2) List history entries")
            print("3) Delete entry by timestamp")
            print("4) Clear all history")
            print("5) Change sort (A=action, T=time)")
            print("6) Return to main menu")
            choice = input("Enter choice: ").strip()

            if choice == "1":
                while True:
                    a = input("Action short name: ").strip()
                    d = input("Details (optional): ").strip()
                    if not a:
                        print("Action required.")
                        continue
                    if len(a) > 50:
                        print("Warning: Action name is very long. Consider shortening it.")
                        proceed = input("Continue anyway? (y/n): ").strip().lower()
                        if proceed != 'y':
                            continue
                        else:
                            break
                    else:
                        break
                e = self.add_history(a, d)
                print(f"Added: {e.timestamp} | {e.action} | {e.details}")

            elif choice == "2":
                items = self.list_history()
                if not items:
                    print("No history.")
                else:
                    print(f"\n{'Timestamp':<20} | {'Action':<26} | Details")
                    print("-" * 80)
                    for p in items:
                        print(f"{p.timestamp:<20} | {p.action:<26} | {p.details}")

            elif choice == "3":
                ts = input("Enter timestamp to delete (format: YYYY-MM-DD HH:MM:SS): ").strip()
                if not ts:
                    print("Error: No timestamp provided.")
                    continue
                
                # Validate timestamp format
                try:
                    from datetime import datetime
                    datetime.fromisoformat(ts.replace(' ', 'T'))
                except ValueError:
                    print("Error: Invalid timestamp format. Use YYYY-MM-DD HH:MM:SS")
                    continue
                
                if self.delete_history_by_timestamp(ts):
                    print("Deleted.")
                else:
                    print("Not found. Check the timestamp format and try again.")

            elif choice == "4":
                if self._list.size() == 0:
                    print("History is already empty.")
                    continue
                
                confirm = input(f"Clear all {self._list.size()} history entries? (y/n): ").strip().lower()
                if confirm == "y":
                    self.clear_history()
                    print("Cleared.")
                else:
                    print("Cancelled.")

            elif choice == "5":
                current_mode = "Action" if self._sort_mode == "action" else "Timestamp"
                print(f"Current sort mode: {current_mode}")
                m = input("Enter new sort mode (A=action, T=time): ").strip().upper()
                
                if m not in ('A', 'T'):
                    print("Error: Invalid sort mode. Use 'A' or 'T'.")
                    continue
                
                new_mode = "action" if m == "A" else "time"
                self.set_sort(new_mode)
                print(f"Sort mode changed to: {new_mode}")

            elif choice == "6":
                break
            else:
                print("Invalid choice. Please select 1-6")

if __name__ == "__main__":
    hm = HistoryManager()
    hm.run()