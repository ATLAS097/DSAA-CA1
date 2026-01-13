import os
import sys
from pathlib import Path

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path

from modules.cipher_detect import KeywordCipherDetector
from modules.keyword_cryptor import KeywordCipherCryptor
from modules.sorted_list import SortedList


class BatchDecryptor:
    """BatchDecryptor handles batch analysis and decryption of files in a folder.

    Behaviour:
    - Gathers all text files in the specified folder (ignores non-txt, log.txt, freq_file, keyword_file, and previously output files)
    - For each file, uses KeywordCipherDetector to score each candidate keyword from keyword_file
    - Uses KeywordCipherCryptor to decrypt the ciphertext with the best keyword
    - Saves decrypted output to new files named file1.txt, file2.txt, etc.
    - Logs the operations in log.txt
    
    """

    def __init__(self, freq_file: str = "englishtext.txt"):
        # Normalize folder and file paths
        self.cwd = os.getcwd()
        # folder may be relative to cwd
        self.freq_file = os.path.join(self.cwd, freq_file) if not os.path.isabs(freq_file) else freq_file
        self.folder = ""
        self.keyword_file = ""

    def _gather_cipher_files(self) -> list[str]:
        if not os.path.isdir(self.folder):
            raise FileNotFoundError(f"Folder not found: {self.folder}")

        files = []
        for name in os.listdir(self.folder):
            path = os.path.join(self.folder, name)
            # include only regular text files; ignore outputs and log or the keyword file itself
            if not os.path.isfile(path):
                continue
            lname = name.lower()
            if not lname.endswith('.txt'):
                continue
            if lname == os.path.basename(self.keyword_file).lower():
                continue
            if lname == os.path.basename(self.freq_file).lower():
                continue
            if lname == 'log.txt':
                continue
            # avoid decrypting files already produced by batch (file1.txt etc)
            if lname.startswith('file') and lname[4:-4].isdigit():
                continue

            files.append(path)

        files.sort()  # deterministic order
        return files

    def _analyze_and_decrypt(self, file_paths: list[str]) -> list[tuple[str, str, str]]:
        """Return list of tuples: (keyword_lower, original_filename, decrypted_text)

        Uses KeywordCipherDetector to infer the best keyword and KeywordCipherCryptor
        to perform the decryption (preserves case and non-alpha characters).
        """
        # Read keyword list once (upper-case)
        if not os.path.exists(self.keyword_file):
            raise FileNotFoundError(f"Keyword file not found: {self.keyword_file}")

        with open(self.keyword_file, 'r', encoding='utf-8') as kf:
            keywords = [line.strip().upper() for line in kf if line.strip()]
        # Build score entries for every (file, keyword)
        entries = []
        # keep raw ciphertext in memory to preserve case
        raw_texts = []
        for fi, file_path in enumerate(file_paths):
            with open(file_path, 'r', encoding='utf-8') as rf:
                raw_cipher = rf.read()
            raw_texts.append((file_path, raw_cipher))

            # use detector to compute score for each candidate keyword
            # we create a detector instance to reuse frequency table and helper methods
            detector = KeywordCipherDetector(self.freq_file, file_path, self.keyword_file)
            for kw in keywords:
                cipher_alphabet = detector.make_cipher_alphabet(kw)
                # use detector.decrypt which uppercases input; compute score on decrypted uppercase
                decrypted_for_score = detector.decrypt(cipher_alphabet, detector.ciphertext)
                score = detector._score(decrypted_for_score)
                entries.append({
                    'file_idx': fi,
                    'file_path': file_path,
                    'keyword': kw,
                    'score': score
                })

        # Greedy assignment: sort entries by score and pick lowest where file and keyword not assigned
        entries.sort(key=lambda e: e['score'])
        assigned_files = set()
        assigned_keywords = set()
        assignments = {}  # file_idx -> keyword

        for e in entries:
            if e['file_idx'] in assigned_files:
                continue
            if e['keyword'] in assigned_keywords:
                continue
            assignments[e['file_idx']] = e['keyword']
            assigned_files.add(e['file_idx'])
            assigned_keywords.add(e['keyword'])
            # stop early if all files assigned
            if len(assigned_files) == len(file_paths):
                break

        results = []
        # For any unassigned files (e.g., not enough keywords), fall back to best keyword allowing reuse
        for fi, (file_path, raw_cipher) in enumerate(raw_texts):
            if fi in assignments:
                kw = assignments[fi]
            else:
                # fallback: use detector.best_keyword() for this file (may reuse keywords)
                detector = KeywordCipherDetector(self.freq_file, file_path, self.keyword_file)
                kw = detector.best_keyword()

            cryptor = KeywordCipherCryptor(kw)
            decrypted = cryptor.decrypt(raw_cipher)
            results.append((kw.lower(), os.path.basename(file_path), decrypted))

        return results

    def write_outputs(self, results: list[tuple[str, str, str]]):
        # Sort by keyword ascending using our custom SortedList (demonstrates custom DS)
        sl = SortedList(key=lambda r: r[0])
        sl.extend(results)
        results_sorted = sl.to_list()

        log_lines = []
        for idx, (keyword, orig_name, decrypted_text) in enumerate(results_sorted, start=1):
            out_name = f"file{idx}.txt"
            out_path = os.path.join(self.folder, out_name)
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(decrypted_text)

            log_lines.append(f"Decrypting: {orig_name} with keyword: {keyword} as: {out_name}")
            print(f"Decrypting: {orig_name} with keyword: {keyword} as: {out_name}\n")

        # write log
        log_path = os.path.join(self.folder, 'log.txt')
        with open(log_path, 'w', encoding='utf-8') as lf:
            lf.write('\n'.join(log_lines))

    def process(self):
        # Validate files
        if not os.path.exists(self.keyword_file):
            raise FileNotFoundError(f"Keyword file not found: {self.keyword_file}")
        if not os.path.exists(self.freq_file):
            raise FileNotFoundError(f"Frequency file not found: {self.freq_file}")

        cipher_files = self._gather_cipher_files()
        if not cipher_files:
            print("No cipher files found in folder.")
            return

        results = self._analyze_and_decrypt(cipher_files)
        self.write_outputs(results)

    def batch_decrypt(self):

        folder_path = input("\nPlease enter the folder name: ").strip()

        keyword_file = input("\nPlease enter the keyword file: ").strip()
        
        # Check if keyword_file doesn't contain .txt and append if necessary
        if not keyword_file.lower().endswith('.txt'):
            proceed = input(f"\nThe keyword file '{keyword_file}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                keyword_file += '.txt'
            

        self.folder = os.path.join(self.cwd, folder_path) if not os.path.isabs(folder_path) else folder_path
        self.keyword_file = os.path.join(self.cwd, keyword_file) if not os.path.isabs(keyword_file) else keyword_file

        # Add validation
        if not os.path.exists(self.folder):
            print(f"Error: Folder '{folder_path}' does not exist.")
            return f"Batch decryption failed: folder not found"
        
        if not os.path.isdir(self.folder):
            print(f"Error: '{folder_path}' is not a directory.")
            return f"Batch decryption failed: not a directory"
        
        if not os.path.exists(self.keyword_file):
            print(f"Error: Keyword file '{keyword_file}' does not exist.")
            return f"Batch decryption failed: keyword file not found"
        
        # Proceed with processing
        try:
            self.process()
        except FileNotFoundError as e:
            print(f"Error: {e}")

        input("\nPress Enter, to continue....\n")

        return f"Batch decryption completed for folder: {self.folder}"
    
if __name__ == "__main__":
    batch_decryptor = BatchDecryptor("englishtext.txt")
    batch_decryptor.batch_decrypt()


