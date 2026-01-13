import os
import sys
from pathlib import Path
import math

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path

from modules.frequency_map import FrequencyMap
from modules.min_heap import MinHeap
from modules.cipher_detect import KeywordCipherDetector
from modules.keyword_cryptor import KeywordCipherCryptor

class SmartKeywordGenerator:
    """Class to find candidate keywords for a Keyword Cipher encrypted text file.

    Behaviour:
    - Loads a frequency table from freq_file
    - Loads ciphertext from user-specified file
    - Generates candidate keywords using smart generation strategies
    - For each candidate keyword:
        - Constructs the corresponding cipher alphabet
        - Decrypts the ciphertext using this alphabet
        - Computes a score based on letter frequency deviation from expected frequencies
    - Selects the keyword with the lowest score as the inferred keyword
    - Displays the top N candidate keywords with their scores
    - Allows user to decrypt with a chosen keyword from the top N
    """

    def __init__(self, freq_file='englishtext.txt'):
        self.freq_file = freq_file
        self.ref_detector = KeywordCipherDetector(freq_file)  # holds reference freq map
        self.ciphertext = ""
        self.upper_cipher = ""
        self.keywords = []
        self.scores = []  # list of (keyword, score)

    def _read_cipher(self, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            self.ciphertext = f.read()
        self.upper_cipher = self.ciphertext.upper()

    def _generate_smart_keywords(self, max_length: int = 10, dict_file: str = 'words_alpha.txt'):
        # Generate candidate keywords using smart strategies:
        # 1. Common cipher-related words with unique letters
        # 2. Words from dictionary file with unique letters only
        # 3. Common patterns and letter sequences
        self.keywords = []
        seen = set()  # avoid duplicates
        
        # Adding Historical/Common cipher keywords
        common_cipher_words = [
            'ZEBRA', 'CRYPTO', 'SECRET', 'CIPHER', 'ENCODE', 'KEYWORD',
            'PUZZLE', 'MYSTERY', 'HIDDEN', 'CODE', 'KEY', 'LOCK',
            'SPHINX', 'ENIGMA', 'AGENT', 'SPY', 'VAULT', 'SAFE'
        ]
        
        for word in common_cipher_words:
            word_upper = word.upper()
            if len(word_upper) <= max_length and self._has_unique_letters(word_upper):
                if word_upper not in seen:
                    self.keywords.append(word_upper)
                    seen.add(word_upper)
        
        # Load from dictionary file (words with unique letters only)
        try:
            with open(dict_file, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip().upper()
                    # Filter: reasonable length, all alphabetic, unique letters
                    if (3 <= len(word) <= max_length and 
                        word.isalpha() and 
                        self._has_unique_letters(word) and
                        word not in seen):
                        self.keywords.append(word)
                        seen.add(word)
                        
                        # Limit dictionary words to avoid too many candidates
                        if len(self.keywords) >= 100000:
                            break
        except FileNotFoundError:
            print(f"Warning: Dictionary file '{dict_file}' not found. Using common keywords only.")
        except Exception as e:
            print(f"Warning: Error reading dictionary: {e}")

        # Add common patterns and letter sequences
        patterns = []

        # 1. English alphabet segments (ABCDE, BCDEF, …)
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for i in range(len(alphabet)):
            for L in range(3, max_length + 1):
                if i + L <= len(alphabet):
                    seq = alphabet[i:i+L]
                    patterns.append(seq)

        # 2. Skipped alphabet sequences (ACE, BDF, …)
        # e.g., skip 2: A, D, G, J…; skip 3: A, E, I, M…
        # Example of skipped sequences: ADGJM, BEHKN, etc.
        for skip in [2, 3]:
            for i in range(len(alphabet)):
                seq = alphabet[i::skip]
                if 3 <= len(seq) <= max_length:
                    patterns.append(seq)

        # 3. Common digraphs & trigraphs
        common_sequences = [
            "THE", "ING", "AND", "ENT", "ION",
            "TH", "HE", "IN", "ER", "AN", "RE", "ON", "AT"
        ]
        patterns.extend([s for s in common_sequences if len(s) <= max_length])

        for pattern in patterns:
            if self._has_unique_letters(pattern) and pattern not in seen:
                self.keywords.append(pattern)
                seen.add(pattern)
                
        print(f"Generated {len(self.keywords)} smart keyword candidates")

    def _has_unique_letters(self, word: str):
        #Check if a word has all unique letters (required for keyword cipher)
        return len(word) == len(set(word))

    def _kasiski_examination(self, min_length: int = 3, max_distance: int = None):
        # Method A: Kasiski Examination - Find repeated sequences and their distances
        # Return list of (length, frequency) sorted by frequency
        # e.g., [('3', 5), ('4', 3), ...]

        text = ''.join(c for c in self.upper_cipher if c.isalpha())
        if max_distance is None:
            max_distance = len(text)
        
        # Find all repeated sequences
        sequences = {}
        for seq_len in range(min_length, min(20, len(text) // 2)):
            for i in range(len(text) - seq_len):
                seq = text[i:i + seq_len]
                if seq not in sequences:
                    sequences[seq] = []
                sequences[seq].append(i)
        
        # Find sequences that repeat and calculate distances
        distances = []
        for seq, positions in sequences.items():
            if len(positions) >= 2:
                for i in range(len(positions) - 1):
                    dist = positions[i + 1] - positions[i]
                    if dist <= max_distance:
                        distances.append(dist)
        
        if not distances:
            return []
        
        # Find factors of all distances
        def get_factors(n):
            # eg: n = [6, 18] -> factors = [2,3,6]
            factors = []
            for i in range(2, min(n + 1, 27)):  # keyword length typically < 26
                if n % i == 0:
                    factors.append(i)
            return factors
        
        # Count frequency of each factor
        factor_counts = {}
        for dist in distances:
            for factor in get_factors(dist):
                factor_counts[factor] = factor_counts.get(factor, 0) + 1
        
        # Sort factor counts
        sorted_factor_counts = sorted(factor_counts.items(), key=lambda x: x[1], reverse=True)

        # Return sorted by frequency (most common factor first)
        # e.g., [(3, 5), (4, 3), ...] (length, frequency)
        return sorted_factor_counts

    def _index_of_coincidence(self, text: str) -> float:
        # Index of Coincidence is a statistical measure of text which helps 
        # determine the likelihood that two randomly selected letters from the text are the same.
        
        # Calculate the Index of Coincidence for a given text segment.
        # IC = Σ(n_i(n_i-1)) / (N(N-1)/c)
        # where n_i = frequency of letter i, N = total letters, c = alphabet size (26 for English)
        

        text = ''.join(c for c in text if c.isalpha())
        N = len(text)
        if N <= 1:
            return 0.0
        
        c = 26  # alphabet size for English
        
        # Count letter frequencies
        freq = {}
        for char in text:
            freq[char] = freq.get(char, 0) + 1
        
        # Calculate IC using normalized formula: Σ(n_i(n_i-1)) / (N(N-1)/c)
        numerator = sum(n_i * (n_i - 1) for n_i in freq.values())
        denominator = N * (N - 1) / c
        
        ic = numerator / denominator if denominator != 0 else 0.0
        return ic

    def _ic_analysis(self, max_period: int = 20) -> list:
        # Method B: Index of Coincidence Analysis
        # Analyze IC for different assumed keyword lengths (periods)
        # Return list of (length, IC) sorted by IC descending

        text = ''.join(c for c in self.upper_cipher if c.isalpha())
        if len(text) < 50:
            return []
        
        results = []
        
        for period in range(2, min(max_period + 1, len(text) // 10)):
            # Split text into 'period' number of sequences
            sequences = [''] * period
            for i, char in enumerate(text):
                sequences[i % period] += char

            # e.g., for period=3, sequences[0] = chars at positions 0,3,6,...
            # For e.g, Text: "THISISANEXAMPLEOFINDEXOFCOINCIDENCE"
            # period=3
            # sequences[0] = "TSAEOLNCE"
            # sequences[1] = "HIIXDFIDNE" 
            
            # Calculate average IC for all sequences
            ics = [self._index_of_coincidence(seq) for seq in sequences if len(seq) > 1]
            if ics:
                avg_ic = sum(ics) / len(ics)
                results.append((period, avg_ic))
        
        # Return sorted by IC (higher = more likely English plaintext)
        return sorted(results, key=lambda x: x[1], reverse=True)

    def _analyze_keyword_length(self, display: bool = True) -> int:
        # Analyze ciphertext to suggest likely keyword length using Kasiski and IC methods.
        # Return the most likely keyword length.

        print("\n[Cryptanalysis: Determining keyword length...]")
        
        # Method A: Kasiski Examination
        kasiski_results = self._kasiski_examination()
        
        # Method B: Index of Coincidence
        ic_results = self._ic_analysis()
        
        if display:
            print("\nKasiski Examination (repeated sequence distances):")
            if kasiski_results:
                for length, freq in kasiski_results[:5]:
                    print(f"  Length {length}: {freq} occurrences")
            else:
                print("  No clear patterns found")
            
            print("\nIndex of Coincidence Analysis:")
            print("Actual Monographic IC for telegraphic English text is around 1.73")
            if ic_results:
                for length, ic in ic_results[:5]:
                    print(f"  Length {length}: IC = {ic:.4f} {'✓ (English-like)' if ic > 1.5 else ''}")
            else:
                print("  Insufficient data")
        
        # Combine both methods: find common lengths
        kasiski_lengths = {length for length, _ in kasiski_results[:10]}
        ic_lengths = {length for length, _ in ic_results[:10]}
        
        # Prefer lengths that appear in both methods
        common_lengths = kasiski_lengths & ic_lengths
        
        if common_lengths:
            # From common lengths, pick the one with IC closest to expected value
            expected_ic = 1.73
            best_length = min(common_lengths, 
                            key=lambda l: abs(next((ic for length, ic in ic_results if length == l), 0) - expected_ic))
            if display:
                print(f"\n[✓] Most likely keyword length: {best_length} (confirmed by both methods)")
            return best_length
        
        # If no common lengths, prefer IC method (more reliable)
        if ic_results:
            expected_ic = 1.73
            best_length = min(ic_lengths,
                            key=lambda l: abs(next((ic for length, ic in ic_results if length == l), 0) - expected_ic))
            if display:
                print(f"\n[✓] Most likely keyword length: {best_length} (based on IC analysis)")
            return best_length
        
        # Fallback to Kasiski
        if kasiski_results:
            best_length = kasiski_results[0][0]
            if display:
                print(f"\n[✓] Most likely keyword length: {best_length} (based on Kasiski)")
            return best_length
        
        # Ultimate fallback
        if display:
            print("\n[!] Could not determine keyword length reliably. Using default: 5")
        return 5

    def _score_keyword(self, keyword: str):
        # Score a keyword by decrypting the ciphertext and measuring frequency deviation
        # Lower score = better match to expected English frequencies
        cipher_alphabet = self.ref_detector.make_cipher_alphabet(keyword)
        decrypted = self.ref_detector.decrypt(cipher_alphabet, self.upper_cipher)
        freq_text = FrequencyMap.from_text(decrypted)
        return freq_text - self.ref_detector.ref_freq

    def _compute_scores(self):
        # Compute scores for all candidate keywords
        heap = MinHeap(key=lambda item: item[1])  # min-heap by score (lower is better)
        for kw in self.keywords:
            score = self._score_keyword(kw)
            heap.add((kw, score))
        self.scores = heap.to_sorted_list()

    def _display_top(self, top_n: int):
        # Display the top N candidate keywords with their scores
        print(f"\nTop {top_n} candidate keywords (lower score = better):")
        for kw, sc in self.scores[:top_n]:
            print(f"  {kw.lower():<12} score: {sc:8.3f}")
            

    def _decrypt_with_choice(self, top_n: int):
        # Allow user to choose a keyword from top N to decrypt and save output
        choice = input("\nEnter a keyword from the list to decrypt (or blank to skip): ").strip().upper()
        if not choice:
            return
        if choice not in [kw for kw, _ in self.scores[:top_n]]:
            print("Keyword not in top list.")
            return
        out_file = input("Enter output filename: ").strip()
        cryptor = KeywordCipherCryptor(choice)
        decrypted = cryptor.decrypt(self.ciphertext)
        try:
            with open(out_file, 'w', encoding='utf-8') as f:
                f.write(decrypted)
            print(f"Saved decrypted output to: {out_file}")
        except Exception as e:
            print(f"Error writing file: {e}")

    def run(self):
        # Main method to run the smart keyword generator process
        cipher_path = input("\nEnter ciphertext file: ").strip()

        # Check if cipher_path doesn't contain .txt and append if necessary
        if not cipher_path.lower().endswith('.txt'):
            proceed = input(f"\nThe file '{cipher_path}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                cipher_path += '.txt'
        
        # Validate file path
        if not cipher_path:
            print("Error: No file path provided.")
            return "Smart keyword generation cancelled: no file"
        
        if not os.path.exists(cipher_path):
            print(f"Error: File '{cipher_path}' not found.")
            return f"Smart keyword generation failed: file not found"

        try:
            self._read_cipher(cipher_path)
        except Exception as e:
            print(f"Error reading ciphertext: {e}")
            return "Smart keyword generation failed: read error"
        
        # Validate ciphertext length
        if len(self.upper_cipher) < 100:
            print("Warning: Ciphertext is very short (<100 characters).")
            print("Cryptanalysis may not be accurate with short messages.")
            confirm = input("Continue anyway? (y/n): ").strip().lower()
            if confirm != 'y':
                return "Smart keyword generation cancelled: text too short"

        # Auto-detect keyword length using cryptanalysis
        auto_detect = input("\nAuto-detect keyword length using cryptanalysis? (Y/n): ").strip().upper()
        
        if auto_detect != 'N':
            detected_length = self._analyze_keyword_length(display=True)
            use_detected = input(f"\nUse detected length ({detected_length})? (Y/n): ").strip().upper()
            
            if use_detected != 'N':
                max_len = detected_length
            else:
                try:
                    max_len = int(input("Enter maximum keyword length to consider (e.g., 10): ").strip())
                except ValueError:
                    print("Invalid length.")
                    return "Smart keyword generation cancelled: invalid length"
        else:
            try:
                max_len = int(input("Enter maximum keyword length to consider (e.g., 10): ").strip())
            except ValueError:
                print("Invalid length.")
                return "Smart keyword generation cancelled: invalid length"
        
        if max_len < 3:
            print("Max length must be >= 3.")
            return "Smart keyword generation cancelled: invalid length"
        self._generate_smart_keywords(max_len)

        try:
            top_n = int(input("Enter how many top candidates to display (e.g., 5): ").strip())
        except ValueError:
            print("Invalid number.")
            return "Smart keyword generation cancelled: invalid number"
        if top_n < 1:
            print("Top count must be >=1.")
            return "Smart keyword generation cancelled: invalid number"

        if not self.keywords:
            print("No keywords generated/loaded.")
            return "Smart keyword generation cancelled: no keywords"

        print(f"\nScoring {len(self.keywords)} keywords... (this may take time)")
        self._compute_scores()
        self._display_top(top_n)
        self._decrypt_with_choice(top_n)
        input("\nPress Enter to continue...")

        # return a summary string which tells what was done
        return f"Brute-force keyword finding completed on file: {cipher_path} with {len(self.keywords)} keywords and best keyword: {self.scores[0][0]}"
    
if __name__ == "__main__":
    bff = SmartKeywordGenerator()
    bff.run()