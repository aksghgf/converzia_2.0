#!/usr/bin/env python3
"""
Test Groq API key and provide instructions for getting a new one
"""

import configparser
import groq

def test_current_groq_key():
    """Test the current API key from config.ini"""
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        api_key = config.get('groq', 'api_key')
        
        if api_key == "your-groq-api-key-here":
            print("❌ Please update your Groq API key in config.ini")
            return False
        
        client = groq.Groq(api_key=api_key)
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": "Hello! Please respond with 'Groq API is working!'"
                }
            ],
            model="llama3-8b-8192",
            max_tokens=50
        )
        
        print("✅ Current Groq API key is working!")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ Current Groq API key failed: {e}")
        return False

def get_new_groq_key_instructions():
    """Provide instructions for getting a new Groq API key"""
    print("\n" + "="*60)
    print("🔑 HOW TO GET A NEW GROQ API KEY")
    print("="*60)
    print("1. Go to Groq Console: https://console.groq.com/")
    print("2. Sign in with your account")
    print("3. Navigate to API Keys section")
    print("4. Click 'Create API Key'")
    print("5. Copy the new API key")
    print("6. Update the config.ini file with the new key")
    print("\n📝 UPDATE CONFIG.INI:")
    print("Replace the current api_key value in [groq] section:")
    print("api_key = \"YOUR_NEW_GROQ_API_KEY_HERE\"")
    print("\n💡 TIP: The API key should be a long string of characters")
    print("💡 AVAILABLE MODELS:")
    print("   - llama3-8b-8192 (Fastest)")
    print("   - llama3-70b-8192 (Most capable)")
    print("   - mixtral-8x7b-32768 (Good balance)")

if __name__ == "__main__":
    print("Testing Groq API Key...")
    print("="*40)
    
    if not test_current_groq_key():
        get_new_groq_key_instructions()
    else:
        print("\n🎉 Your Groq API key is working correctly!") 