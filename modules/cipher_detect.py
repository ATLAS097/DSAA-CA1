import os
import string
import sys
from pathlib import Path

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path

from modules.frequency_map import FrequencyMap
from modules.keyword_cryptor import KeywordCipherCryptor

class KeywordCipherDetector:
    """Class to detect the keyword used in a Keyword Cipher encrypted text file.
    

    Behaviour:
    - Loads a frequency table from freq_file
    - Loads ciphertext from cipher_file
    - Loads candidate keywords from keyword_file
    - For each candidate keyword:
        - Constructs the corresponding cipher alphabet
        - Decrypts the ciphertext using this alphabet
        - Computes a score based on letter frequency deviation from expected frequencies
    - Selects the keyword with the lowest score as the inferred keyword
    - Provides an option to decrypt the ciphertext using the inferred keyword and save to output file
    
    """

    def __init__(self, freq_file, cipher_file=None, keyword_file=None):
        # Load ciphertext, keywords, and frequency table
        self.freq_table = self._load_frequency(freq_file)
        # reference FrequencyMap created in _load_frequency
        # kept as self.ref_freq for scoring
        self.ciphertext = None
        self.keywords = None

        if cipher_file and keyword_file:
            self.ciphertext = self._read_ciphertext(cipher_file)
            self.keywords = self._read_keywords(keyword_file)

    def _load_frequency(self, path):
        freq = {}
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                # Each line: LETTER,VALUE
                letter, val = line.strip().split(",")
                # Store as dictionary key: letter, value: frequency percentage
                freq[letter.upper()] = float(val)
        # create a FrequencyMap representation for reference frequencies
        # scale used to convert percent floats into counts (arbitrary but consistent)
        self.ref_freq = FrequencyMap.from_percent_dict(freq, scale=1000)
        return freq
    
    def _read_keywords(self, path):
        with open(path, "r", encoding="utf-8") as f:
            keywords = []
            for line in f:
                keywords.append(line.strip().upper())
            return keywords
    
    def _read_ciphertext(self, path):
        with open(path, "r", encoding="utf-8") as f:
            # Read and return uppercase text
            return f.read().upper()

    def make_cipher_alphabet(self, keyword):
        # Create cipher alphabet eg: ZEBRASCDFGHIJKLMNOPQTUVWXY with keyword ZEBRAS
        keyword = "".join(dict.fromkeys(keyword.upper()))
        rest = [ch for ch in string.ascii_uppercase if ch not in keyword]
        return keyword + "".join(rest)

    def decrypt(self, cipher_alphabet, text):

         # use KeywordCipherCryptor to decrypt text with given cipher_alphabet
        cryptor = KeywordCipherCryptor(cipher_alphabet)
        decrypted_text = cryptor.decrypt(text)

        return decrypted_text

    def _get_letter_freq(self, text):
        # Return a FrequencyMap constructed from the text
        return FrequencyMap.from_text(text)

    def _score(self, text):
        freq_text = self._get_letter_freq(text)
        # Use FrequencyMap subtraction to compute distance to reference
        return freq_text - self.ref_freq

    def best_keyword(self):
        scores = {}
        for keyword in self.keywords:
            cipher_alphabet = self.make_cipher_alphabet(keyword)
            decrypted = self.decrypt(cipher_alphabet, self.ciphertext)
            score = self._score(decrypted)
            scores[keyword] = score
        # Select keyword with the lowest score as it shows closest match
        best_keyword = min(scores, key=scores.get)
        return best_keyword
    
    def infer_keyword(self):
        print("Please enter the file to analyze:", end=" ")
        cipher_file = input().strip()

        # Check if cipher_file doesn't contain .txt and append if necessary
        if not cipher_file.lower().endswith(".txt"):
            proceed = input(f"\nThe file '{cipher_file}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                cipher_file += '.txt'
            
        # Validate file exists
        if not os.path.exists(cipher_file):
            print(f"Error: File '{cipher_file}' not found.")
            return "Infer Cipher failed: File Not Found."

        print("\nPlease enter the keyword file:", end=" ")
        keyword_file = input().strip()

        # Check if keyword_file doesn't contain .txt and append if necessary
        if not keyword_file.lower().endswith(".txt"):
            proceed = input(f"\nThe file '{keyword_file}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                keyword_file += '.txt'

        # Validate file exists
        if not os.path.exists(keyword_file):
            print(f"Error: File '{keyword_file}' not found.")
            return "Infer Cipher failed: File Not Found."

        # Load ciphertext and keywords
        self.ciphertext = self._read_ciphertext(cipher_file)
        self.keywords = self._read_keywords(keyword_file)

        # Infer the best keyword
        best_keyword = self.best_keyword()

        print(f"\nThe inferred keyword is: {best_keyword.lower()}")
        print("Would you want to decrypt this file using this key? y/n:", end=" ")
        choice = input().strip().lower()

        if choice == "y":
            print("\nPlease enter an output file:", end=" ")
            output_file = input().strip()

            # Check if output_file doesn't contain .txt and append if necessary
            if not output_file.lower().endswith(".txt"):
                output_file += '.txt'

            cipher_alphabet = self.make_cipher_alphabet(best_keyword)
            decrypted_text = self.decrypt(cipher_alphabet, self.ciphertext)

            with open(output_file, "w", encoding="utf-8") as f:
                f.write(decrypted_text)

            print("\nDecryption complete. File saved as:", output_file)

        input("\nPress Enter, to continue...")

        return f"Inferred keyword: {best_keyword} from file: {cipher_file}"

if __name__ == "__main__":

    detector = KeywordCipherDetector("englishtext.txt")
    detector.infer_keyword()