#!/usr/bin/env python3
"""
Online Mode - Google Gemini API integration
Handles online search using Google Gemini API
"""

import requests
import json
import os
from typing import Optional



class OnlineMode:
    def __init__(self):
        self.api_key = self._get_api_key()
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
        self.session = requests.Session()
        
    def _get_api_key(self) -> Optional[str]:
        """Get API key from environment variable or config file"""
        # Try Google Gemini environment variable first
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key:
            return api_key
            
        # Try Gemini API key in config file
        config_file = 'config.json'
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    return config.get('openrouter_api_key')
            except:
                pass
                
        return None
        
    def get_answer(self, query: str) -> str:
        """
        Get answer from OpenRouter API
        
        Args:
            query: The search query
            
        Returns:
            Answer string or error message
        """
        if not self.api_key:
            return self._get_fallback_response(query)
            
        try:
            # Prepare the request
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
            }
            
            # Create a focused prompt for coding questions in OpenRouter's message format
            data = {
                "model": "deepseek/deepseek-chat-v3.1",
                "messages": [
                    {"role": "system", "content": "You are an expert programming assistant. Provide a concise, accurate answer to this coding question."},
                    {"role": "user", "content": query}
                ],
                "stream": False
            }
            
            # Make the API request
            response = self.session.post(self.base_url, headers=headers, json=data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    return content.strip()
                else:
                    return "No response generated from API"
                    
            elif response.status_code == 400:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Bad request')
                return f"API Error: {error_msg}"
                
            elif response.status_code == 401:
                 return "API Error: Invalid API key or authorization failed"
                 
            elif response.status_code == 404:
                return f"API Error: HTTP 404 - The model or endpoint '{data['model']}' was not found. Check the model name and API URL."
            
            elif response.status_code == 429:
                return "API Error: Rate limit exceeded. Please try again later."
                
            else:
                return f"API Error: HTTP {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Request timeout. Please check your internet connection."
            
        except requests.exceptions.ConnectionError:
            return "Connection error. Please check your internet connection."
            
        except requests.exceptions.RequestException as e:
            return f"Request error: {str(e)}"
            
        except Exception as e:
            return f"Unexpected error: {str(e)}"
            
    def _get_fallback_response(self, query: str) -> str:
        """Provide fallback response when API key is not available"""
        return f"""API Key Required

To use online mode, you need to set up your OpenRouter API key.

Option 1: Environment Variable
Set OPENROUTER_API_KEY environment variable:
export OPENROUTER_API_KEY="your_api_key_here"

Option 2: Config File
Create a config.json file with:
{{
    "openrouter_api_key": "your_api_key_here"
}}

Get your API key from: https://openrouter.ai

Query: {query}
Current mode: Offline (no API key configured)"""
        
    def test_connection(self) -> bool:
        """Test if the API connection is working"""
        if not self.api_key:
            return False
            
        try:
            test_query = "What is Python?"
            response = self.get_answer(test_query)
            return not response.startswith("API Error") and not response.startswith("Request error")
        except:
            return False
            
    def get_api_status(self) -> dict:
        """Get API status information"""
        return {
            "has_api_key": bool(self.api_key),
            "connection_working": self.test_connection() if self.api_key else False,
            "api_key_source": "environment" if os.getenv('OPENROUTER_API_KEY') else "config_file" if os.path.exists('config.json') else "none"
        }