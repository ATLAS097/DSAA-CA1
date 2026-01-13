import math
import os
import string
import sys
from pathlib import Path

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path
    
from modules.frequency_map import FrequencyMap

class LetterFrequencyAnalyzer:
    """Class to analyze and display letter frequency distribution from a text file.
    
    Behaviour:
    - Reads text from a specified file
    - Analyzes letter frequency using FrequencyMap
    - Displays a histogram of letter frequencies (A-Z)
    - Displays percentage frequencies for each letter
    - Displays the top 5 most frequent letters
    
    """

    def __init__(self):
        self.ALPH = string.ascii_uppercase
        self.letter_freq = FrequencyMap()
        self.pct = {}
        self.top5 = []

    def __read_file(self):
        # Read text from the given file.
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # Validate file is not empty
            if not text.strip():
                print(f"Warning: File '{self.filename}' is empty.")
                return ""
            
            # Check if file contains any letters
            if not any(c.isalpha() for c in text):
                print(f"Warning: File '{self.filename}' contains no letters to analyze.")
                return ""
            
            return text
        except FileNotFoundError:
            print(f"Error: File '{self.filename}' not found.")
            raise
        except Exception as e:
            print(f"Error reading file: {e}")
            return ""

    def __analyze_text(self, text: str):
        if not text:
            return False

        # Use FrequencyMap to compute counts and percentages
        # FrequencyMap.from_text returns a new FrequencyMap instance - assign it.
        self.letter_freq = FrequencyMap.from_text(text)
        # If there are no letters, all counts will be zero.
        if all(v == 0 for _, v in self.letter_freq.items()):
            return False

        self.pct = self.letter_freq.percentages()
        # top_n returns list of (letter, percent)
        self.top5 = self.letter_freq.top_n(5)
        return True

    def __build_histogram(self):
        # Build histogram rows for terminal display.
        max_height = len(self.ALPH)
        rows_for = {}
        for ch in self.ALPH:
            rows_for[ch] = int(math.ceil(self.pct[ch] / (100.0 / max_height)))

        hist_rows = []
        for row in range(max_height, 0, -1):
            row_chars = ["* " if rows_for[ch] >= row else "  " for ch in self.ALPH]
            hist_rows.append(" ".join(row_chars))

        axis = "_" * (len(self.ALPH) * 3 + 2) # +2 for padding
        labels = "  ".join(self.ALPH)

        return hist_rows + [axis, labels]

    def __display(self):
        # Display histogram, percentages, and top 5 frequencies.
        text = self.__read_file()
        if text is None:
            return

        if not self.__analyze_text(text):
            print("No letters found.")
            return

        hist_block = self.__build_histogram()
        pct_lines = [f"   |{ch}-{self.pct[ch]:5.2f}%" for ch in self.ALPH] + ["|"] # '|' at the end for the bottom line
        top5_lines = [
            "   TOP 5 FREQ",
            "   " + "-" * 10
        ] + [f"   |{ch}- {self.pct[ch]:>5.2f}%" for ch, cnt in self.top5]

        hist_width = len(hist_block[0])
        pct_width = max(len(s) for s in pct_lines)
        combined_height = max(len(hist_block), len(pct_lines), len(top5_lines))

        print()
        # center the top5 block vertically with some offset
        lines_to_skip_top5 = int(combined_height / 2 - len(top5_lines) / 2)

        for i in range(combined_height):
            left = hist_block[i] if i < len(hist_block) else " " * hist_width
            middle = pct_lines[i] if i < len(pct_lines) else ""
            # uses lines_to_skip_top5 to center top5 block vertically
            right = top5_lines[i - lines_to_skip_top5] if lines_to_skip_top5 - 1 < i < len(top5_lines) + lines_to_skip_top5 else ""
            print(f"{left}{middle.ljust(pct_width)}   {right}")

        input("\nPress enter key, to continue....")

    def display_distribution(self):
        filename = input("\nPlease enter the file you want to analyze: ").strip()

        # Check if filename doesn't contain .txt and append if necessary
        if not filename.lower().endswith('.txt'):
            proceed = input(f"\nThe file '{filename}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                filename += '.txt'

        # Validate file exists
        if not os.path.exists(filename):
            print(f"Error: File '{filename}' not found.")
            return "Freq Dist failed: File Not Found."

        self.filename = filename
        self.__display()

        return f"Displayed frequency distribution for file: {self.filename}"

if __name__ == "__main__":
    analyzer = LetterFrequencyAnalyzer()
    analyzer.display_distribution()