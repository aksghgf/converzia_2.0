#!/usr/bin/env python3
"""
Script to create a .env file with API keys
"""

def create_env_file():
    """Create a .env file with the API keys"""
    
    env_content = """# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Groq API Configuration
GROQ_API_KEY=your_groq_api_key_here

# Brevo (Sendinblue) Configuration
BREVO_API_KEY=your_brevo_api_key_here

# Sender Information
SENDER_NAME=Your Name
SENDER_EMAIL=your-email@example.com

# HubSpot Configuration
HUBSPOT_TOKEN=your_hubspot_token_here
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ .env file created successfully!")
        print("📝 The .env file contains your API keys and configuration.")
        print("🔒 Make sure to add .env to your .gitignore file to keep your keys secure.")
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def check_gitignore():
    """Check if .env is in .gitignore"""
    try:
        with open('.gitignore', 'r') as f:
            content = f.read()
            if '.env' in content:
                print("✅ .env is already in .gitignore")
                return True
            else:
                print("⚠️ .env is not in .gitignore - adding it now...")
                with open('.gitignore', 'a') as f:
                    f.write('\n# Environment variables\n.env\n')
                print("✅ Added .env to .gitignore")
                return True
    except FileNotFoundError:
        print("⚠️ .gitignore not found - creating it with .env...")
        with open('.gitignore', 'w') as f:
            f.write('# Environment variables\n.env\n')
        print("✅ Created .gitignore with .env")
        return True
    except Exception as e:
        print(f"❌ Error checking .gitignore: {e}")
        return False

if __name__ == "__main__":
    print("Creating .env file...")
    print("=" * 40)
    
    if create_env_file():
        check_gitignore()
        print("\n🎉 Setup complete! You can now use environment variables.")
        print("💡 The application will automatically load from .env file.")
    else:
        print("\n❌ Setup failed. Please check the error above.") 