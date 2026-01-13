import os

class KeywordCipherCryptor():
    """Class to handle Keyword Cipher encryption and decryption.
    
    Behaviour:
    - Initializes with a keyword to create the cipher alphabet
    - Provides methods to encrypt and decrypt text and files
    
    """

    def __init__(self, keyword=''):

        self.keyword = None
        self.cipher_alphabet = None
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

        if keyword:
            kw = keyword.upper()
            # If caller passed a full 26-letter cipher alphabet, accept it directly
            if len(kw) == 26 and set(kw) == set(self.alphabet):
                self.keyword = None
                self.cipher_alphabet = kw
            else:
                self.keyword = kw
                self.cipher_alphabet = self._create_cipher_alphabet()

    def _create_cipher_alphabet(self):
        seen = set()
        cipher_alphabet = []

        for char in self.keyword.upper():
            if char not in seen and char in self.alphabet:
                seen.add(char)
                cipher_alphabet.append(char)

        for char in self.alphabet:
            if char not in seen:
                seen.add(char)
                cipher_alphabet.append(char)
        
        # debugging prints
        # print(cipher_alphabet)
        # print(''.join(cipher_alphabet))

        return ''.join(cipher_alphabet)

    def encrypt(self, plaintext):
        if not self.cipher_alphabet:
            raise ValueError("Cipher alphabet not set. Please set a keyword first.")

        ciphertext = []

        for char in plaintext:
            # map only A-Z letters; preserve case of the original
            upper_char = char.upper()
            if upper_char in self.alphabet:
                index = self.alphabet.index(upper_char)
                mapped = self.cipher_alphabet[index]
                # preserve original case
                if char.islower():
                    ciphertext.append(mapped.lower())
                else:
                    ciphertext.append(mapped)
            else:
                ciphertext.append(char)

        return ''.join(ciphertext)

    def decrypt(self, ciphertext):
        # check that cipher_alphabet to use is set
        if not self.cipher_alphabet:
            raise ValueError("Cipher alphabet not set. Please set a keyword first.")

        plaintext = []

        for char in ciphertext:
            # map only A-Z letters; preserve case of the original
            upper_char = char.upper()
            if upper_char in self.cipher_alphabet:
                index = self.cipher_alphabet.index(upper_char)
                mapped = self.alphabet[index]
                # preserve original case
                if char.islower():
                    plaintext.append(mapped.lower())
                else:
                    plaintext.append(mapped)
            else:
                plaintext.append(char)

        return ''.join(plaintext)
    
    def encrypt_file(self, input_file, output_file):
        try:
            with open(input_file, 'r', encoding="utf-8") as f:
                plaintext = f.read()
            ciphertext = self.encrypt(plaintext)
            with open(output_file, 'w', encoding="utf-8") as f:
                f.write(ciphertext)
        except Exception as e:
            print(f"An error occurred during encryption: {e}")

    def decrypt_file(self, input_file, output_file):
        try:
            with open(input_file, 'r', encoding="utf-8") as f:
                ciphertext = f.read()
            plaintext = self.decrypt(ciphertext)
            with open(output_file, 'w', encoding="utf-8") as f:
                f.write(plaintext)
        except Exception as e:
            print(f"An error occurred during decryption: {e}")

    def crypt_file(self):
        choice = input('\nEnter "E" for Encrypt or "D" for Decrypt: ').strip().upper()
        if choice not in ('E', 'D'):
            print("Invalid choice; please enter E or D.")
            return "Cryptor failed: Invalid Choice"

        action = 'encrypt' if choice == 'E' else 'decrypt'
        file_to_process = input(f"\nPlease enter the file you want to {action}: ").strip()

        # Check if file_to_process doesn't contain .txt and append if necessary
        if not file_to_process.lower().endswith('.txt'):
            proceed = input(f"\nThe file '{file_to_process}' does not have a .txt extension. Do you want to append '.txt' to it? (y/n): ").strip().lower()
            if proceed == 'y':
                file_to_process += '.txt'

        if not file_to_process:
            print("No file entered.")
            return "Cryptor failed: No File Specified."

        # Validate file exists
        if not os.path.exists(file_to_process):
            print(f"Error: File '{file_to_process}' not found.")
            return "Cryptor failed: File Not Found."
        
        keyword = input("\nEnter the keyword: ").strip().upper()
        if not keyword:
            print("No keyword entered.")
            return "Cryptor failed: No Keyword Entered."
        
        # Validate keyword contains only letters
        if not keyword.isalpha():
            print("Error: Keyword must contain only alphabetic characters.")
            return "Cryptor failed: Invalid Keyword."
        
        # Validate keyword has unique letters
        if len(set(keyword)) != len(keyword):
            print("Warning: Keyword contains duplicate letters. This may reduce cipher security.")
            confirm = input("Continue anyway? (y/n): ").strip().lower()
            if confirm != 'y':
                return "Cryptor cancelled by user."
        
        # Set the keyword and create the cipher alphabet
        self.keyword = keyword
        self.cipher_alphabet = self._create_cipher_alphabet()

        output_file = input("\nPlease enter an output file: ").strip()
        if not output_file:
            print("No output file entered.")
            return "Cryptor failed: No Output File Specified."
        # Check if output_file doesn't contain .txt and append if necessary
        if not output_file.lower().endswith(".txt"):
                output_file += '.txt'
        
        # Warn if output file exists
        if os.path.exists(output_file):
            overwrite = input(f"File '{output_file}' already exists. Overwrite? (y/n): ").strip().lower()
            if overwrite != 'y':
                print("Operation cancelled.")
                return "Cryptor cancelled by user."
        
        if choice == 'E':
            self.encrypt_file(file_to_process, output_file)
        else:
            self.decrypt_file(file_to_process, output_file)

        input("\nPress Enter to continue....\n")

        return f"Run {action} on file {file_to_process} with keyword {keyword}"
    
if __name__ == "__main__":
    cryptor = KeywordCipherCryptor()
    cryptor.crypt_file()