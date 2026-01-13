import sys
from pathlib import Path

# Make sure we can import from modules when run directly
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent # go to same folder as main.py
    sys.path.insert(0, str(project_root)) # add project root to path
    

from modules.keyword_cryptor import KeywordCipherCryptor
from modules.display_dist import LetterFrequencyAnalyzer
from modules.cipher_detect import KeywordCipherDetector
from modules.batch_decrypt import BatchDecryptor
from modules.smart_keyword_generator import SmartKeywordGenerator
from modules.history_manager import HistoryManager

class ui():
    """Class to handle user interface for the Keyword Cipher Encrypted Message Analyzer.
    
    Behaviour:
    - Displays welcome message
    - Presents a menu of options to the user
    - Handles user input and invokes corresponding functionalities
    
    """
    def __init__(self):
        # create single instances so we can attach history logging
        self.cryptor = KeywordCipherCryptor()
        self.dist_analyzer = LetterFrequencyAnalyzer()
        self.detector = KeywordCipherDetector("englishtext.txt")
        self.batch = BatchDecryptor('englishtext.txt')
        self.smart_generator = SmartKeywordGenerator('englishtext.txt')
        self.history = HistoryManager()

        self.options = {
            1: ['Encrypt/Decrypt File', self._wrap(self.cryptor.crypt_file, 'encrypt_decrypt')],
            2: ['Letter frequency distribution', self._wrap(self.dist_analyzer.display_distribution, 'freq_display')],
            3: ['Infer cipher keyword', self._wrap(self.detector.infer_keyword, 'infer_keyword')],
            4: ['Batch Decryption', self._wrap(self.batch.batch_decrypt, 'batch_decrypt')],
            5: ['Smart Keyword Generator', self._wrap(self.smart_generator.run, 'smart_keyword_generation')],
            6: ['History (Action Log)', self.history.run],
            7: ['Exit', self.exit_module]
        }

    def _wrap(self, func, action_name: str):
        """Return a callable that runs `func()` and then logs the action to history."""
        def runner():
            try:
                details = func()
                # record a simple history entry; details left empty because many
                # module functions prompt interactively for filenames
                self.history.add_history(action_name, f"{details}")
            except Exception as e:
                # still log the failure
                self.history.add_history(action_name + "_error", str(e))
                print(f"Error while running {action_name}: {e}")
        return runner

    def __welcome_display(self):
        print("*" * 59)
        print("* ST1507 DSAA: Welcome to:".ljust(58) + "*")
        print("*".ljust(58) + "*")
        print("*      ~ Keyword Cipher Encrypted Message Analyzer ~      *")
        print("*" + "_" * 57 + "*")
        print("*".ljust(58) + "*")
        print("*  - Done by: Kaung Myat San(2408655)".ljust(58) + "*")
        print("*  - Class DAAA/2A/22".ljust(58) + "*")
        print("*" * 59)
        input("\nPress Enter, to continue....")

    def exit_module(self):
        import sys
        print("\nBye, thanks for using ST1507 DSAA: Keyword Cipher Encrypted Message Analyzer")
        sys.exit()

    def start(self):
        self.__welcome_display()

        max_retries = 3
        retry_count = 0

        while True:
            # Display menu and get user choice
            print("\nPlease select your choice: (1,2,3,4,5,6,7)")
            for i, option in self.options.items():
                print(f"{i}. {option[0]}")
            
            try:
                choice_input = input("Enter your choice: ").strip()
                
                if not choice_input:
                    print("Error: No input provided. Please enter a number.")
                    continue
                
                choice = int(choice_input)
                retry_count = 0  # Reset retry count on valid input

            except ValueError:
                retry_count += 1
                print("Invalid input. Please enter a number corresponding to the options.")

                if retry_count >= max_retries:
                    print(f"\nToo many invalid attempts ({max_retries}). Exiting...")
                    self.exit_module()
                continue

            # Handle user choice
            if choice not in self.options.keys():
                print(f"Error: Invalid choice '{choice}'. Please select from 1-7.")
                continue
                
            if self.options[choice][1]:
                try:
                    self.options[choice][1]()
                except KeyboardInterrupt:
                    print("\n\nOperation interrupted by user.")
                    continue
                except Exception as e:
                    print(f"\nUnexpected error: {e}")
                    print("Returning to main menu...")
            else:
                print("This option is not yet implemented.")

if __name__ == "__main__":
    ui_instance = ui()
    ui_instance.start()