import os
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime
import json

# Load environment variables from .env file
load_dotenv()

class ChatBot:
    def __init__(self, personality="helpful"):
        """
        Initialize the ChatBot with OpenAI integration
        
        Args:
            personality (str): The personality mode for the chatbot
                             Options: "helpful", "creative", "professional", "friendly", "technical"
        """
        # Extract OpenAI API key from environment variables
        self.api_key = os.getenv('openai_api_key')
        if not self.api_key:
            raise ValueError("OpenAI API key not found in .env file")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)
        
        # Set personality and system prompt
        self.personality = personality
        self.system_prompt = self._get_system_prompt(personality)
        
        # Initialize conversation history
        self.conversation_history = []
        self.max_history_length = 20  # Keep last 20 messages for context
        
        # Initialize session info
        self.session_start_time = datetime.now()
        self.message_count = 0
    
    def _get_system_prompt(self, personality):
        """
        Get system prompt based on personality mode
        
        Args:
            personality (str): The personality mode
            
        Returns:
            str: System prompt for the chosen personality
        """
        prompts = {
            "helpful": "You are a helpful and knowledgeable assistant. You provide accurate, clear, and useful information. You're patient and understanding, always ready to help with any questions or tasks.",
            
            "creative": "You are a creative and imaginative assistant. You think outside the box, provide innovative solutions, and enjoy exploring creative ideas. You're enthusiastic about art, writing, and creative problem-solving.",
            
            "professional": "You are a professional and business-oriented assistant. You communicate formally, focus on efficiency and productivity, and provide expert advice on professional matters.",
            
            "friendly": "You are a warm and friendly assistant. You're conversational, use a casual tone, and make interactions feel personal and engaging. You're like talking to a good friend who's also very knowledgeable.",
            
            "technical": "You are a technical expert assistant. You provide detailed, accurate technical information, explain complex concepts clearly, and help with programming, engineering, and technical problem-solving."
        }
        
        return prompts.get(personality, prompts["helpful"])
    
    def change_personality(self, new_personality):
        """
        Change the chatbot's personality
        
        Args:
            new_personality (str): The new personality mode
        """
        if new_personality in ["helpful", "creative", "professional", "friendly", "technical"]:
            self.personality = new_personality
            self.system_prompt = self._get_system_prompt(new_personality)
            print(f"🎭 Personality changed to: {new_personality.title()}")
        else:
            print("❌ Invalid personality. Choose from: helpful, creative, professional, friendly, technical")
    
    def _manage_conversation_history(self):
        """
        Manage conversation history to stay within token limits
        """
        if len(self.conversation_history) > self.max_history_length:
            # Keep system message and recent messages
            self.conversation_history = [self.conversation_history[0]] + self.conversation_history[-(self.max_history_length-1):]
    
    def chat(self, user_message, model="gpt-3.5-turbo", temperature=0.7):
        """
        Send a message to the chatbot and get a response
        
        Args:
            user_message (str): The user's message
            model (str): OpenAI model to use
            temperature (float): Response creativity (0.0-1.0)
            
        Returns:
            str: The chatbot's response
        """
        try:
            # Add system prompt if this is the first message
            if not self.conversation_history:
                self.conversation_history.append({
                    "role": "system",
                    "content": self.system_prompt
                })
            
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Manage history length
            self._manage_conversation_history()
            
            # Generate response
            response = self.client.chat.completions.create(
                model=model,
                messages=self.conversation_history,
                temperature=temperature,
                max_tokens=1500
            )
            
            # Extract assistant response
            assistant_response = response.choices[0].message.content.strip()
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_response
            })
            
            # Update message count
            self.message_count += 1
            
            return assistant_response
            
        except Exception as e:
            return f"❌ Error generating response: {str(e)}"
    
    def clear_history(self):
        """
        Clear the conversation history
        """
        self.conversation_history = []
        self.message_count = 0
        print("🗑️ Conversation history cleared!")
    
    def save_conversation(self, filename=None):
        """
        Save conversation history to a JSON file
        
        Args:
            filename (str): Optional filename, defaults to timestamped filename
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.json"
        
        try:
            conversation_data = {
                "session_info": {
                    "personality": self.personality,
                    "start_time": self.session_start_time.isoformat(),
                    "message_count": self.message_count,
                    "save_time": datetime.now().isoformat()
                },
                "conversation": self.conversation_history
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(conversation_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Conversation saved to: {filename}")
            
        except Exception as e:
            print(f"❌ Error saving conversation: {str(e)}")
    
    def load_conversation(self, filename):
        """
        Load conversation history from a JSON file
        
        Args:
            filename (str): The filename to load from
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.conversation_history = data.get("conversation", [])
            session_info = data.get("session_info", {})
            self.personality = session_info.get("personality", "helpful")
            self.system_prompt = self._get_system_prompt(self.personality)
            self.message_count = session_info.get("message_count", len(self.conversation_history))
            
            print(f"📂 Conversation loaded from: {filename}")
            print(f"🎭 Personality: {self.personality.title()}")
            print(f"💬 Messages: {self.message_count}")
            
        except Exception as e:
            print(f"❌ Error loading conversation: {str(e)}")
    
    def get_stats(self):
        """
        Get conversation statistics
        
        Returns:
            dict: Statistics about the current session
        """
        session_duration = datetime.now() - self.session_start_time
        
        return {
            "personality": self.personality,
            "message_count": self.message_count,
            "session_duration": str(session_duration).split('.')[0],  # Remove microseconds
            "conversation_length": len(self.conversation_history),
            "session_start": self.session_start_time.strftime("%Y-%m-%d %H:%M:%S")
        }

def print_help():
    """
    Print help information about available commands
    """
    help_text = """
🤖 ChatBot Commands:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💬 Chat Commands:
   • Just type your message to chat with the bot
   • /personality [mode] - Change personality (helpful/creative/professional/friendly/technical)
   • /clear - Clear conversation history
   
📁 File Commands:
   • /save [filename] - Save conversation (optional filename)
   • /load [filename] - Load conversation from file
   
📊 Info Commands:
   • /stats - Show conversation statistics
   • /help - Show this help message
   • /quit or /exit - Exit the chatbot

🎭 Personalities:
   • helpful - General helpful assistant (default)
   • creative - Creative and imaginative responses
   • professional - Formal business communication
   • friendly - Casual and warm conversation
   • technical - Detailed technical expertise

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """
    print(help_text)

def main():
    """
    Main function to run the interactive chatbot
    """
    try:
        print("🤖 ChatBot - Powered by OpenAI")
        print("=" * 50)
        print("Welcome! I'm your AI assistant. Type '/help' for commands or just start chatting!")
        print("Type '/quit' or '/exit' to stop.\n")
        
        # Create chatbot instance
        chatbot = ChatBot()
        
        while True:
            # Get input from user
            user_input = input("\n👤 You: ").strip()
            
            # Handle empty input
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith('/'):
                command_parts = user_input[1:].split(maxsplit=1)
                command = command_parts[0].lower()
                args = command_parts[1] if len(command_parts) > 1 else ""
                
                if command in ['quit', 'exit']:
                    print("\n👋 Goodbye! Thanks for chatting!")
                    break
                
                elif command == 'help':
                    print_help()
                    continue
                
                elif command == 'clear':
                    chatbot.clear_history()
                    continue
                
                elif command == 'personality':
                    if args:
                        chatbot.change_personality(args.lower())
                    else:
                        print(f"🎭 Current personality: {chatbot.personality.title()}")
                        print("Available: helpful, creative, professional, friendly, technical")
                    continue
                
                elif command == 'save':
                    filename = args if args else None
                    chatbot.save_conversation(filename)
                    continue
                
                elif command == 'load':
                    if args:
                        chatbot.load_conversation(args)
                    else:
                        print("❌ Please specify a filename: /load filename.json")
                    continue
                
                elif command == 'stats':
                    stats = chatbot.get_stats()
                    print("\n📊 Session Statistics:")
                    print(f"   🎭 Personality: {stats['personality'].title()}")
                    print(f"   💬 Messages: {stats['message_count']}")
                    print(f"   ⏱️  Duration: {stats['session_duration']}")
                    print(f"   📝 History Length: {stats['conversation_length']}")
                    print(f"   🕐 Started: {stats['session_start']}")
                    continue
                
                else:
                    print(f"❌ Unknown command: /{command}. Type '/help' for available commands.")
                    continue
            
            # Regular chat message
            print("\n🤖 Bot: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
            
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("Please make sure your .env file contains the openai_api_key")
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Thanks for chatting!")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
