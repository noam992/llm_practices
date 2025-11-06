import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

class BilingualTranslator:
    def __init__(self):
        # Extract OpenAI API key from environment variables
        self.api_key = os.getenv('openai_api_key')
        if not self.api_key:
            raise ValueError("OpenAI API key not found in .env file")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)
    
    def detect_language(self, text):
        """
        Detect if the text is in Hebrew or English
        
        Args:
            text (str): The text to analyze
            
        Returns:
            str: 'hebrew' or 'english'
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a language detector. Analyze the given text and determine if it's written in Hebrew or English. Respond with only 'hebrew' or 'english' (lowercase, no additional text)."
                    },
                    {
                        "role": "user",
                        "content": f"What language is this text: {text}"
                    }
                ],
                max_tokens=10,
                temperature=0.1
            )
            
            detected_language = response.choices[0].message.content.strip().lower()
            return detected_language if detected_language in ['hebrew', 'english'] else 'english'
            
        except Exception as e:
            # Default to English if detection fails
            return 'english'
    
    def translate_text(self, text):
        """
        Translate text automatically based on detected language
        Hebrew -> English, English -> Hebrew
        
        Args:
            text (str): The text to translate
            
        Returns:
            tuple: (detected_language, translation)
        """
        try:
            # Detect the language of input text
            detected_language = self.detect_language(text)
            
            if detected_language == 'hebrew':
                # Translate Hebrew to English
                target_language = 'English'
                system_prompt = "You are a professional translator. Translate the given Hebrew text to English. Provide only the English translation without any additional explanation or formatting."
                user_prompt = f"Translate this Hebrew text to English: {text}"
            else:
                # Translate English to Hebrew
                target_language = 'Hebrew'
                system_prompt = "You are a professional translator. Translate the given English text to Hebrew. Provide only the Hebrew translation without any additional explanation or formatting."
                user_prompt = f"Translate this English text to Hebrew: {text}"
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            translation = response.choices[0].message.content.strip()
            return detected_language, translation
            
        except Exception as e:
            return "unknown", f"Error translating text: {str(e)}"

def main():
    """
    Main function to run the bilingual translator
    """
    try:
        # Create translator instance
        translator = BilingualTranslator()
        
        print("Bilingual Translator (Hebrew ↔ English)")
        print("=" * 40)
        print("Enter text in Hebrew or English - it will be automatically detected and translated.")
        print("Type 'quit' or 'exit' to stop the program.\n")
        
        while True:
            # Get input from user
            input_text = input("Enter text: ").strip()
            
            # Check if user wants to quit
            if input_text.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
            
            # Skip empty input
            if not input_text:
                print("Please enter some text to translate.\n")
                continue
            
            # Translate text
            print("Detecting language and translating...")
            detected_language, translation = translator.translate_text(input_text)
            
            # Display result
            if detected_language == 'hebrew':
                print(f"Detected: Hebrew")
                print(f"English translation: {translation}\n")
            elif detected_language == 'english':
                print(f"Detected: English")
                print(f"Hebrew translation: {translation}\n")
            else:
                print(f"Translation result: {translation}\n")
            
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("Please make sure your .env file contains the openai_api_key")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()