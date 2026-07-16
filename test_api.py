#!/usr/bin/env python3
"""
Test Google Gemini API directly
"""

import requests
import json
import os

def test_gemini_api():
    """Test Google Gemini API directly"""
    
    # Load API key from environment variable or config
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key and os.path.exists('config.json'):
        with open('config.json', 'r') as f:
            config = json.load(f)
            api_key = config.get('gemini_api_key')
    
    # If still no api key, skip the test
    if not api_key:
        import pytest
        pytest.skip("No Gemini API key found (set GEMINI_API_KEY or add 'gemini_api_key' to config.json)")
    
    print(f"API Key: {api_key[:10]}...{api_key[-10:]}")
    
    # Test with different endpoints
    endpoints = [
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent",
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
        "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent"
    ]
    
    any_success = False
    for endpoint in endpoints:
        print(f"\nTesting endpoint: {endpoint}")
        
        try:
            headers = {
                'Content-Type': 'application/json',
            }
            
            data = {
                "contents": [{
                    "parts": [{
                        "text": "What is Python?"
                    }]
                }]
            }
            
            url = f"{endpoint}?key={api_key}"
            response = requests.post(url, headers=headers, json=data, timeout=10)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
            if response.status_code == 200:
                print("✓ SUCCESS!")
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    content = result['candidates'][0]['content']['parts'][0]['text']
                    print(f"Answer: {content[:100]}...")
                any_success = True
                break
            else:
                print(f"✗ Failed with status {response.status_code}")
                
        except Exception as e:
            print(f"✗ Error: {e}")
    
    assert any_success, "No endpoints returned 200"

if __name__ == "__main__":
    test_gemini_api()
