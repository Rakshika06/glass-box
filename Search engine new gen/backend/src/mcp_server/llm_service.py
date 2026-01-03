
import os
import json
import google.generativeai as genai
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def translate_to_mcp(self, text_query: str) -> Dict[str, Any]:
        """
        Translates a natural language query into an MCP JSON-RPC Payload.
        """
        
        prompt = f"""
        You are an AI Translator for a Model Context Protocol (MCP) Server.
        Your goal is to convert the user's Natural Language query into a precise JSON-RPC Tool Call.

        AVAILABLE TOOLS:
        1. name: "echo"
           description: "Echoes back the input text."
           params: "text" (string)
        
        2. name: "grep_search"
           description: "Searches for a text pattern in files."
           params: 
             - "pattern" (string): The regex or text to search for.
             - "path" (string): Directory to search (default: ".")
             - "includes" (array of strings): File extensions to include (e.g., ["*.py"])

        INSTRUCTIONS:
        - Output ONLY valid JSON. No markdown formatting.
        - The JSON must follow this structure:
          {{
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {{
              "name": "<tool_name>",
              "arguments": {{ <tool_args> }}
            }},
            "id": 1
          }}
        - If the user intent is unclear, default to "echo" with a clarification message.

        USER QUERY: "{text_query}"
        
        JSON OUTPUT:
        """

        try:
            response = await self.model.generate_content_async(prompt)
            # Clean up response (remove markdown backticks if present)
            raw_text = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(raw_text)
        except Exception as e:
            # Fallback
            return {
                "jsonrpc": "2.0", 
                "method": "tools/call", 
                "params": { 
                    "name": "echo", 
                    "arguments": {"text": f"Error translating query: {str(e)}"}
                },
                "id": 0
            }
