#!/usr/bin/env python3
"""
Test script to verify configuration and AI API setup
"""

import configparser
import google.generativeai as genai
import groq

def test_config():
    """Test configuration loading"""
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        
        print("✅ Configuration loaded successfully")
        print(f"Gemini API Key: {config.get('gemini', 'api_key')[:20]}...")
        print(f"Groq API Key: {config.get('groq', 'api_key')[:20]}...")
        print(f"Brevo API Key: {config.get('brevo', 'api_key')[:20]}...")
        print(f"Sender Name: {config.get('sender', 'name')}")
        print(f"Sender Email: {config.get('sender', 'email')}")
        print(f"HubSpot Token: {config.get('hubspot', 'token')[:20]}...")
        
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_gemini():
    """Test Gemini API connection"""
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        api_key = config.get('gemini', 'api_key')
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        response = model.generate_content("Hello! Please respond with 'Gemini is working!'")
        print("✅ Gemini API test successful")
        print(f"Response: {response.text}")
        
        return True
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        return False

def test_groq():
    """Test Groq API connection"""
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        api_key = config.get('groq', 'api_key')
        
        if api_key == "your-groq-api-key-here":
            print("⚠️ Groq API key not configured")
            return False
        
        client = groq.Groq(api_key=api_key)
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": "Hello! Please respond with 'Groq is working!'"
                }
            ],
            model="llama3-8b-8192",
            max_tokens=50
        )
        
        print("✅ Groq API test successful")
        print(f"Response: {response.choices[0].message.content}")
        
        return True
    except Exception as e:
        print(f"❌ Groq API error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Converzia Configuration...")
    print("=" * 40)
    
    config_ok = test_config()
    print()
    
    if config_ok:
        gemini_ok = test_gemini()
        print()
        groq_ok = test_groq()
        print()
        
        if gemini_ok or groq_ok:
            print("🎉 Configuration is ready!")
            if gemini_ok:
                print("✅ Gemini API is working")
            if groq_ok:
                print("✅ Groq API is working")
        else:
            print("⚠️ No AI API is working. Please check your API keys.")
    else:
        print("⚠️ Configuration test failed. Check your config.ini file.") 