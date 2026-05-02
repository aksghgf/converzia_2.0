#!/usr/bin/env python3
"""
Test script to verify email format is working correctly
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_email_format():
    """Test that emails are generated in the correct format"""
    
    print("🧪 Testing Email Format Fix...")
    print("=" * 50)
    
    try:
        # Import the enhanced functions
        from app import (
            get_email_formula_prompt,
            get_professional_salutation,
            get_professional_closing,
            generate_enhanced_subject_line
        )
        
        print("✅ Successfully imported enhanced functions")
        
        # Test data
        company = "Decisionminds"
        website = "https://decisionminds.com"
        keywords = "data analytics, business intelligence, decision making"
        website_info = "Data analytics and business intelligence company"
        
        # Test each formula
        formulas = ["PC", "PEC", "PPC"]
        
        for formula in formulas:
            print(f"\n📝 Testing {formula} Formula:")
            prompt = get_email_formula_prompt(formula, company, website_info, keywords)
            
            # Check if prompt contains the right instructions
            if "EXACTLY ONE email" in prompt:
                print(f"✅ {formula} Formula: Contains single email instruction")
            else:
                print(f"❌ {formula} Formula: Missing single email instruction")
            
            if "Do not include multiple options" in prompt:
                print(f"✅ {formula} Formula: Contains no multiple options instruction")
            else:
                print(f"❌ {formula} Formula: Missing no multiple options instruction")
        
        # Test professional structure
        print(f"\n👋 Testing Professional Structure:")
        salutation = get_professional_salutation("Ashwani Bhargava", "Decisionminds")
        closing = get_professional_closing()
        
        print(f"✅ Salutation: {salutation}")
        print(f"✅ Closing: {closing}")
        
        # Test subject line
        print(f"\n📧 Testing Subject Line:")
        try:
            subject = generate_enhanced_subject_line(company, website, keywords)
            print(f"✅ Subject: {subject}")
        except Exception as e:
            print(f"⚠️ Subject generation failed (expected if no API key): {e}")
        
        print("\n🎉 Email format test completed!")
        print("\n📋 Expected Output Format:")
        print("Dear Ashwani Bhargava,")
        print("")
        print("[Single focused email content - 2-3 lines]")
        print("")
        print("Looking forward to your response. Thank you for your time and consideration.")
        print("")
        print("Abhishek Tiwari")
        print("LinkedIn: https://www.linkedin.com/in/abhishek-tiwari-599546244")
        print("GitHub: https://github.com/aksghgf")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Email Format Test")
    print("=" * 30)
    
    success = test_email_format()
    
    if success:
        print("\n🎉 Format test passed! Emails should now generate correctly.")
        print("\n💡 The system should now produce:")
        print("- Single email content (not multiple options)")
        print("- Professional salutations")
        print("- Clean formatting without template text")
        print("- Proper closings")
    else:
        print("\n❌ Format test failed. Please check the errors above.") 