#!/usr/bin/env python3
"""
Test Gemini API key and provide instructions for getting a new one
"""

import google.generativeai as genai

def test_current_key():
    """Test the current API key from config.ini"""
    try:
        # Test with the current key
        api_key = "AIzaSyCfA5h36t-eAao13Vyjl5xRyglrKCuTZlA"
        genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Hello! Please respond with 'API key is working!'")
        
        print("✅ Current API key is working!")
        print(f"Response: {response.text}")
        return True
        
    except Exception as e:
        print(f"❌ Current API key failed: {e}")
        return False

def get_new_key_instructions():
    """Provide instructions for getting a new API key"""
    print("\n" + "="*60)
    print("🔑 HOW TO GET A NEW GEMINI API KEY")
    print("="*60)
    print("1. Go to Google AI Studio: https://makersuite.google.com/app/apikey")
    print("2. Sign in with your Google account")
    print("3. Click 'Create API Key'")
    print("4. Copy the new API key")
    print("5. Update the config.ini file with the new key")
    print("\n📝 UPDATE CONFIG.INI:")
    print("Replace the current api_key value in [gemini] section:")
    print("api_key = \"YOUR_NEW_API_KEY_HERE\"")
    print("\n💡 TIP: The API key should start with 'AIza' and be about 39 characters long")

if __name__ == "__main__":
    print("Testing Gemini API Key...")
    print("="*40)
    
    if not test_current_key():
        get_new_key_instructions()
    else:
        print("\n🎉 Your API key is working correctly!") 