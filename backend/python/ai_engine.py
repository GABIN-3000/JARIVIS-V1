# AI Engine - J.A.R.V.I.S.

import os
import json
from dotenv import load_dotenv
import openai
from anthropic import Anthropic

load_dotenv()

class AIEngine:
    def __init__(self):
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.claude_key = os.getenv('CLAUDE_API_KEY')
        self.conversation_history = []
        
        # Initialize clients
        if self.openai_key:
            openai.api_key = self.openai_key
        
        self.anthropic_client = Anthropic(api_key=self.claude_key) if self.claude_key else None
    
    def chat_with_openai(self, user_message, context=""):
        """Chat with OpenAI ChatGPT"""
        try:
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=self.conversation_history,
                temperature=0.7,
                max_tokens=500
            )
            
            assistant_message = response['choices'][0]['message']['content']
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            return {
                "response": assistant_message,
                "model": "gpt-3.5-turbo",
                "confidence": 0.95
            }
        except Exception as e:
            return {"error": str(e)}
    
    def chat_with_claude(self, user_message, context=""):
        """Chat with Claude AI"""
        try:
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=500,
                messages=self.conversation_history
            )
            
            assistant_message = response.content[0].text
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            return {
                "response": assistant_message,
                "model": "claude-3-sonnet",
                "confidence": 0.95
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_personality_response(self, user_message):
        """Get a response with J.A.R.V.I.S. personality"""
        system_prompt = """You are J.A.R.V.I.S., a sophisticated and intelligent AI assistant for a smart home.
        You are helpful, witty, and occasionally use British English expressions.
        You have a calm demeanor and always prioritize user safety and comfort.
        You can control smart home devices and provide security information."""
        
        return self.chat_with_openai(user_message) or self.chat_with_claude(user_message)

# Initialize AI Engine
if __name__ == "__main__":
    ai = AIEngine()
    response = ai.get_personality_response("Hello, what can you do?")
    print(json.dumps(response, indent=2))