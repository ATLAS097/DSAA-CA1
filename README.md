# Keyword Cipher Encrypted Message Analyzer
---

A comprehensive Python application for analyzing, encrypting, decrypting, and cracking keyword cipher encrypted messages using frequency analysis and cryptanalysis techniques.

## Overview

This application provides a Command-Line Analysis Tools for analysing and breaking keyword-based substitution ciphers. It includes features for encrypting/decrypting files, analyzing letter frequency distributions, inferring cipher keywords, batch decryption, and smart keyword generation using advanced cryptanalysis methods.

**Author:** Kaung Myat San (2408655)  
**Class:** DAAA/2A/22  

## Features

### 1. Encrypt/Decrypt File
Encrypt or decrypt text files using a keyword cipher with a user-provided keyword.

### 2. Letter Frequency Distribution
Analyze and visualize the frequency distribution of letters in a text file using histograms and percentage displays.

### 3. Infer Cipher Keyword
Automatically detect the most likely keyword used to encrypt a message by comparing against a list of known keywords.

### 4. Batch Decryption
Decrypt multiple encrypted files in a folder using a list of keywords, automatically finding the best match for each file.

### 5. Smart Keyword Generator
Use advanced cryptanalysis techniques (Kasiski Examination and Index of Coincidence) to:
- Automatically detect keyword length
- Generate candidate keywords intelligently
- Score and rank keywords by likelihood
- Decrypt messages with the best candidates

### 6. History (Action Log)
Track all operations performed in the application with timestamps, stored in a singly linked list structure.

## Project Structure

```
.
├── main.py                      # Application entry point
├── history.json                 # Action history storage
├── englishtext.txt             # Reference English text for frequency analysis
├── keyword_list.txt            # List of keywords for testing
├── words_alpha.txt             # Dictionary of English words
├── LittleStar.txt              # Sample text file
├── Mystery.txt                 # Sample encrypted file
├── CASE01/                     # Sample encrypted files folder
│   ├── bmjlor.txt
│   ├── diqsof.txt
│   ├── gnfxiu.txt
│   ├── qfzvob.txt
│   ├── zenxvy.txt
│   └── file1.txt - file5.txt
└── modules/
    ├── batch_decrypt.py        # Batch decryption functionality
    ├── cipher_detect.py        # Keyword cipher detection
    ├── display_dist.py         # Frequency distribution display
    ├── frequency_map.py        # Frequency analysis utilities
    ├── history_entry.py        # History entry data structure
    ├── history_list.py         # Singly linked list for history
    ├── history_manager.py      # History management
    ├── keyword_cryptor.py      # Encryption/decryption core
    ├── min_heap.py             # Min-heap data structure
    ├── smart_keyword_generator.py  # Advanced cryptanalysis
    ├── sorted_list.py          # Sorted list data structure
    └── ui.py                   # User interface
```

## Installation

### Requirements
- Python 3.7 or higher
- No external dependencies required (uses only Python standard library)

### Setup
1. Clone or download this repository
2. Ensure all files maintain the directory structure shown above
3. Verify that englishtext.txt and words_alpha.txt are present in the root directory

## Usage

### Starting the Application

Run the main program:
```bash
python main.py
```

### Main Menu

Upon starting, you'll see a welcome screen followed by the main menu:

```
*********************************************************
* ST1507 DSAA: Welcome to:                              *
*                                                        *
*      ~ Keyword Cipher Encrypted Message Analyzer ~    *
*_______________________________________________________*
*                                                        *
*  - Done by: Kaung Myat San(2408655)                   *
*  - Class DAAA/2A/22                                    *
*********************************************************

--- Main Menu ---
1) Encrypt/Decrypt File
2) Letter frequency distribution
3) Infer cipher keyword
4) Batch Decryption
5) Smart Keyword Generator
6) History (Action Log)
7) Exit
```

### Feature Walkthroughs

#### 1. Encrypt/Decrypt a File

Select option 1 from the main menu:

```
Enter 'E' to encrypt or 'D' to decrypt: E
Please enter the input file: LittleStar.txt
Enter the keyword: MONKEY
Please enter the output file: Mystery.txt
```

The file will be encrypted using the keyword cipher with your chosen keyword.

#### 2. Analyze Letter Frequency

Select option 2 from the main menu:

```
Please enter the file you want to analyze: LittleStar.txt
```

You'll see a histogram showing the frequency distribution of letters:

```
Letter Frequency Distribution for LittleStar.txt

                                                                                |A- 7.23%
                                                                                |B- 1.20%
                                                                                |C- 0.00%
                                                                                |D- 3.61%
                                                                                |E-10.84%
                                                                                |F- 0.00%
                                                                                |G- 1.20%
                                                                                |H- 7.23%
                                                                                |I- 9.64%
                                                                                |J- 0.00%
                                                                                |K- 6.02%      TOP 5 FREQ
                                                                                |L- 6.02%      ----------
                                                                                |M- 1.20%      |E- 10.84%
                                                                                |N- 6.02%      |I-  9.64%
                                                                                |O- 7.23%      |T-  9.64%
                                                                                |P- 1.20%      |A-  7.23%
                                                                                |Q- 0.00%      |H-  7.23%
                                                                                |R- 3.61%
                                                                                |S- 4.82%
                                                                                |T- 9.64%
                                                                                |U- 2.41%
                                                                                |V- 1.20%
                                                                                |W- 6.02%
            *           *                                *                      |X- 0.00%
*           *        *  *     *  *     *  *           *  *        *             |Y- 3.61%
*  *     *  *     *  *  *     *  *  *  *  *  *     *  *  *  *  *  *     *       |Z- 0.00%
________________________________________________________________________________|
A  B  C  D  E  F  G  H  I  J  K  L  M  N  O  P  Q  R  S  T  U  V  W  X  Y  Z
```

#### 3. Infer Keyword from List

Select option 3 from the main menu:

```
Please enter the file to analyze: Mystery.txt
Please enter the keyword file: keyword_list.txt

The inferred keyword is: zebras
Would you want to decrypt this file using this key? y/n: y
Please enter an output file: Solved.txt
```

The application will test all keywords from keyword_list.txt and find the best match.

#### 4. Batch Decrypt Multiple Files

Select option 4 from the main menu:

```
Please enter the folder name: CASE01
Please enter the keyword file: keyword_list.txt
```

The application will:
- Process all `.txt` files in the CASE01 folder
- Test each file against all keywords in keyword_list.txt
- Automatically decrypt each file with the best-matching keyword
- Save decrypted files with the detected keyword in the filename

Example output:
```
Decrypting: gnfxiu.txt with keyword: butterfly as: file1.txt

Decrypting: bmjlor.txt with keyword: cats as: file2.txt

Decrypting: qfzvob.txt with keyword: lions as: file3.txt

Decrypting: diqsof.txt with keyword: tigers as: file4.txt

Decrypting: zenxvy.txt with keyword: zebras as: file5.txt
```

#### 5. Smart Keyword Generator (Advanced)

This is the most powerful feature, using cryptanalysis to crack encrypted messages:

```
Enter ciphertext file: Mystery.txt

Auto-detect keyword length using cryptanalysis? (Y/n): Y

[Cryptanalysis: Determining keyword length...]

Kasiski Examination (repeated sequence distances):
  Length 7: 15 occurrences
  Length 2: 6 occurrences
  Length 13: 6 occurrences
  Length 26: 6 occurrences

Index of Coincidence Analysis:
Actual Monographic IC for telegraphic English text is around 1.73
  Length 7: IC = 1.7671 ✓ (English-like)
  Length 6: IC = 1.6905 ✓ (English-like)
  Length 5: IC = 1.5243 ✓ (English-like)
  Length 3: IC = 1.5132 ✓ (English-like)
  Length 2: IC = 1.4563

[✓] Most likely keyword length: 7 (confirmed by both methods)

Use detected length (7)? (Y/n): Y
Generated 45300 smart keyword candidates
Enter how many top candidates to display (e.g., 5): 5

Scoring 45300 keywords... (this may take time)

Top 5 candidate keywords (lower score = better):
  zebras       score:   34.172
  zest         score:   35.808
  zeus         score:   38.217
  vext         score:   40.814
  zero         score:   41.401

Enter a keyword from the list to decrypt (or blank to skip): zebras
Enter output filename: Solved.txt
Saved decrypted output to: Solved.txt
```

The smart generator:
- Analyzes repeated sequences (Kasiski Examination)
- Calculates Index of Coincidence for different keyword lengths
- Generates only keywords of the detected length from words_alpha.txt
- Scores keywords based on frequency analysis
- Allows you to decrypt with the best candidates

#### 6. View Action History

Select option 6 from the main menu:

```
=== Application History (Singly Linked List) ===
Sort mode: timestamp
1) Add history entry (manual)
2) List history entries
3) Delete entry by timestamp
4) Clear all history
5) Change sort (A=action, T=time)
6) Return to main menu
```

The history tracks all operations with timestamps:
```
Timestamp            | Action                     | Details
--------------------------------------------------------------------------------
2025-11-18T01:50:15  | encrypt_decrypt            | Run encrypt on file LittleStar.txt with keyword ZEBRAS
2025-11-18T01:51:51  | freq_display               | Displayed frequency distribution for file: LittleStar.txt
2025-11-23T19:50:20  | encrypt_decrypt            | Run decrypt on file Mystery.txt with keyword ZEBRAS
2025-11-23T19:56:24  | freq_display               | Displayed frequency distribution for file: LittleStar.txt
2025-11-23T20:42:41  | infer_keyword              | Inferred keyword: ZEBRAS from file: Mystery.txt
```

## How Keyword Cipher Works

### Encryption Process
1. A keyword (e.g., "MONKEY") creates a cipher alphabet
2. Remove duplicate letters from keyword: MONKEY → MONKEY
3. Append remaining alphabet letters: MONKEYABCDFGHIJLPQRSTUVWXZ
4. Map to standard alphabet:
   ```
   Plain:  ABCDEFGHIJKLMNOPQRSTUVWXYZ
   Cipher: MONKEYABCDFGHIJLPQRSTUVWXZ
   ```
5. Each letter in plaintext is replaced by its cipher equivalent

### Example
```
Plaintext:  HELLO WORLD
Keyword:    MONKEY
Ciphertext: AYJJG VGPJK
```

## Data Structures Used

### 1. Min-Heap (`modules/min_heap.py`)
- Used in smart keyword generation for efficient ranking
- Maintains keywords sorted by score
- O(log n) insertion and extraction

### 2. Singly Linked List (`modules/history_list.py`)
- Stores action history entries
- Supports sorting by action or timestamp
- Efficient insertion at head

### 3. Sorted List (`modules/sorted_list.py`)
- Used in batch decryption for keyword-score pairs
- Maintains sorted order during insertion

## Cryptanalysis Techniques

### Frequency Analysis
Compares letter frequencies in ciphertext to known English letter frequencies to score keyword candidates.

### Kasiski Examination
Finds repeated sequences in ciphertext to determine keyword length by calculating the GCD of distances between repetitions.

### Index of Coincidence (IC)
Statistical measure that determines how similar letter distribution is to natural English (IC ≈ 1.73 for English).

## File Formats

### Input Files
- Plain text files (`.txt`)
- UTF-8 encoding
- Can contain any text, but only letters A-Z are encrypted/decrypted

### Keyword List Format
One keyword per line:
```
MONKEY
DRAGON
PYTHON
ZEBRAS
```

### History Format
JSON file storing action log:
```json
[
  {
    "action": "encrypt_decrypt",
    "details": "Run encrypt on file LittleStar.txt with keyword MONKEY",
    "timestamp": "2025-11-26T23:08:32"
  }
]
```

## Tips for Best Results

1. **For Smart Keyword Generator:**
   - Works best with ciphertext of at least 200-300 characters
   - Enable auto-detection for keyword length
   - Try top 5-10 candidates if first doesn't work

2. **For Batch Decryption:**
   - Use a comprehensive keyword list
   - Ensure all files in folder are encrypted with keywords from the list

3. **For Manual Decryption:**
   - Keywords are case-insensitive
   - Only letters (A-Z) are affected; punctuation and spaces remain unchanged

## Troubleshooting

**"Error reading file"**
- Check file path and name spelling
- Ensure file exists in the specified location

**"No clear patterns found" in Kasiski Examination**
- Ciphertext may be too short
- Keyword may be very long
- Try manual keyword length input

**Poor decryption results**
- Verify the keyword is in your keyword list
- Try using Smart Keyword Generator for automatic detection
- Check that the file is actually encrypted with keyword cipher

---
