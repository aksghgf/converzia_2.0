#!/usr/bin/env python3
"""
Test Groq API for email generation
"""

import configparser
import groq

def test_groq_email_generation():
    """Test Groq API for email generation"""
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        api_key = config.get('groq', 'api_key')
        
        if api_key == "YOUR_NEW_GROQ_API_KEY_HERE":
            print("❌ Please update your Groq API key in config.ini")
            return False
        
        client = groq.Groq(api_key=api_key)
        
        # Test email generation prompt
        test_prompt = """
        Write a short, professional job application email for a software developer position.
        Keep it under 5 sentences and make it engaging.
        """
        
        response = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": test_prompt
                }
            ],
            model="llama3-8b-8192",
            max_tokens=200,
            temperature=0.7
        )
        
        print("✅ Groq API test successful!")
        print(f"Generated email: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ Groq API test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Groq API for Email Generation...")
    print("=" * 50)
    
    if test_groq_email_generation():
        print("\n🎉 Groq API is ready for email generation!")
        print("💡 You can now run: streamlit run app.py")
    else:
        print("\n⚠️ Please check your Groq API key and try again.") 