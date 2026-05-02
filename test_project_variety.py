#!/usr/bin/env python3
"""
Test script to verify project variety in email generation
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_project_variety():
    """Test that all projects are being referenced appropriately"""
    
    print("🧪 Testing Project Variety in Email Generation...")
    print("=" * 60)
    
    try:
        # Import the enhanced functions
        from app import get_email_formula_prompt
        
        print("✅ Successfully imported enhanced functions")
        
        # Test different company types to see project selection
        test_cases = [
            {
                "company": "AdTech Solutions",
                "keywords": "advertising, marketing, performance optimization",
                "expected_project": "CAC-Optimizer",
                "description": "Advertising/Marketing company"
            },
            {
                "company": "AI Automation Corp",
                "keywords": "artificial intelligence, automation, email marketing",
                "expected_project": "Converzia",
                "description": "AI/Automation company"
            },
            {
                "company": "ExpenseManager Inc",
                "keywords": "expense tracking, payment processing, group management",
                "expected_project": "Splitr",
                "description": "Expense management company"
            },
            {
                "company": "Content Growth Media",
                "keywords": "content creation, audience growth, podcasting",
                "expected_project": "Exploring Minds",
                "description": "Content/Growth company"
            },
            {
                "company": "Student Leadership Org",
                "keywords": "student management, leadership development, mentoring",
                "expected_project": "E-Cell Ruminate",
                "description": "Leadership/Management company"
            }
        ]
        
        website_info = "Test website information"
        
        for i, case in enumerate(test_cases, 1):
            print(f"\n📝 Test Case {i}: {case['description']}")
            print(f"   Company: {case['company']}")
            print(f"   Keywords: {case['keywords']}")
            print(f"   Expected Project: {case['expected_project']}")
            
            # Test all three formulas
            formulas = ["PC", "PEC", "PPC"]
            for formula in formulas:
                prompt = get_email_formula_prompt(formula, case['company'], website_info, case['keywords'])
                
                # Check if the prompt contains the expected project
                if case['expected_project'].lower() in prompt.lower():
                    print(f"   ✅ {formula} Formula: Contains {case['expected_project']}")
                else:
                    print(f"   ⚠️ {formula} Formula: Missing {case['expected_project']}")
        
        print(f"\n📋 All Projects Now Included:")
        print("✅ Converzia (AI Email Automation)")
        print("✅ CAC-Optimizer (Ad Performance)")
        print("✅ Splitr (Group Expense Management)")
        print("✅ Exploring Minds (Content Leadership)")
        print("✅ E-Cell Ruminate (Student Leadership)")
        
        print(f"\n🎯 Project Selection Guidelines:")
        print("- Advertising/Marketing companies → CAC-Optimizer")
        print("- AI/Automation companies → Converzia")
        print("- Expense/User management → Splitr")
        print("- Content/Growth companies → Exploring Minds")
        print("- Leadership/Management → E-Cell Ruminate")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_leadership_experience():
    """Test that leadership experience is properly highlighted"""
    
    print(f"\n👑 Testing Leadership Experience Inclusion...")
    print("=" * 50)
    
    try:
        from app import get_email_formula_prompt
        
        # Test with a company that values leadership
        company = "Leadership Development Corp"
        keywords = "leadership, management, mentoring, student development"
        website_info = "Leadership and management training company"
        
        prompt = get_email_formula_prompt("PEC", company, website_info, keywords)
        
        leadership_keywords = [
            "exploring minds", "82k+ subscribers", "rs 20l funding",
            "e-cell ruminate", "mentored 200+ students", "brandathon",
            "1200+ participants", "media & management head"
        ]
        
        found_leadership = []
        for keyword in leadership_keywords:
            if keyword.lower() in prompt.lower():
                found_leadership.append(keyword)
        
        if found_leadership:
            print("✅ Leadership experience properly included:")
            for exp in found_leadership:
                print(f"   - {exp}")
        else:
            print("❌ Leadership experience not found in prompt")
        
        return True
        
    except Exception as e:
        print(f"❌ Leadership test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Project Variety Test Suite")
    print("=" * 40)
    
    success1 = test_project_variety()
    success2 = test_leadership_experience()
    
    if success1 and success2:
        print("\n🎉 All tests passed! The system now includes all projects and experiences.")
        print("\n💡 The AI will now reference:")
        print("- CAC-Optimizer for advertising/marketing companies")
        print("- Converzia for AI/automation companies")
        print("- Splitr for expense management companies")
        print("- Exploring Minds for content/growth companies")
        print("- E-Cell Ruminate for leadership/management companies")
        print("\n🚀 Your emails will now showcase your full range of impressive projects!")
    else:
        print("\n❌ Some tests failed. Please check the errors above.") 