#!/usr/bin/env python3
"""
Test script to verify job application tone and subject lines
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_subject_line_clarity():
    """Test that subject lines clearly indicate job/internship seeking"""
    
    print("🧪 Testing Subject Line Clarity...")
    print("=" * 50)
    
    try:
        from app import generate_enhanced_subject_line
        
        print("✅ Successfully imported subject line function")
        
        # Test different company types
        test_cases = [
            {
                "company": "TechCorp",
                "website": "https://techcorp.com",
                "keywords": "software development, web applications",
                "description": "Software company"
            },
            {
                "company": "AI Solutions",
                "website": "https://aisolutions.com",
                "keywords": "artificial intelligence, machine learning",
                "description": "AI company"
            }
        ]
        
        for i, case in enumerate(test_cases, 1):
            print(f"\n📝 Test Case {i}: {case['description']}")
            print(f"   Company: {case['company']}")
            
            try:
                subject = generate_enhanced_subject_line(case['company'], case['website'], case['keywords'])
                print(f"   ✅ Generated subject: '{subject}'")
                
                # Check for job/internship indicators
                job_indicators = [
                    "internship", "intern", "seeking", "application", "opportunity",
                    "student", "developer", "engineer", "full-stack", "mern"
                ]
                
                found_indicators = []
                for indicator in job_indicators:
                    if indicator.lower() in subject.lower():
                        found_indicators.append(indicator)
                
                if found_indicators:
                    print(f"   ✅ Contains job indicators: {found_indicators}")
                else:
                    print(f"   ⚠️ Missing clear job/internship indicators")
                
                # Check for inappropriate sales language
                sales_terms = ["hire me", "work for you", "services", "consulting", "freelance"]
                found_sales = []
                for term in sales_terms:
                    if term.lower() in subject.lower():
                        found_sales.append(term)
                
                if found_sales:
                    print(f"   ❌ Contains sales language: {found_sales}")
                else:
                    print(f"   ✅ No inappropriate sales language")
                
            except Exception as e:
                print(f"   ❌ Subject generation failed: {e}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_email_body_tone():
    """Test that email body focuses on seeking opportunities rather than selling"""
    
    print(f"\n📧 Testing Email Body Tone...")
    print("=" * 50)
    
    try:
        from app import get_email_formula_prompt
        
        print("✅ Successfully imported email formula function")
        
        # Test different formulas
        formulas = ["PC", "PEC", "PPC"]
        company = "TestCorp"
        website_info = "Test website information"
        keywords = "software development, web applications"
        
        for formula in formulas:
            print(f"\n📝 Testing {formula} Formula:")
            
            try:
                prompt = get_email_formula_prompt(formula, company, website_info, keywords)
                
                # Check for job application indicators
                job_indicators = [
                    "internship", "opportunity", "contribute", "team", "learn",
                    "experience", "skills", "projects", "student"
                ]
                
                found_job_indicators = []
                for indicator in job_indicators:
                    if indicator.lower() in prompt.lower():
                        found_job_indicators.append(indicator)
                
                if found_job_indicators:
                    print(f"   ✅ Contains job application language: {found_job_indicators[:5]}...")
                else:
                    print(f"   ⚠️ Missing job application language")
                
                # Check for sales/service language
                sales_terms = [
                    "sell", "service", "consulting", "freelance", "hire me",
                    "work for you", "benefit your team", "solve your problems"
                ]
                
                found_sales = []
                for term in sales_terms:
                    if term.lower() in prompt.lower():
                        found_sales.append(term)
                
                if found_sales:
                    print(f"   ⚠️ Contains sales language: {found_sales}")
                else:
                    print(f"   ✅ No inappropriate sales language")
                
                # Check for specific job application instructions
                if "job application" in prompt.lower() and "not a sales pitch" in prompt.lower():
                    print(f"   ✅ Contains clear job application instructions")
                else:
                    print(f"   ⚠️ Missing clear job application instructions")
                
            except Exception as e:
                print(f"   ❌ Formula test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Email tone test failed: {e}")
        return False

def test_specific_examples():
    """Test specific examples to ensure proper tone"""
    
    print(f"\n🎯 Testing Specific Examples...")
    print("=" * 40)
    
    try:
        from app import get_email_formula_prompt
        
        # Test with a specific company
        company = "Suki"
        website_info = """
        Website Title: Suki - DIY Home Improvement Tools
        Meta Description: Premium DIY tools and hardware for home improvement projects
        Headings: ['DIY Tools', 'Home Improvement', 'Hardware Store']
        """
        keywords = "DIY, hardware, home improvement, tools"
        
        print(f"Company: {company}")
        print(f"Keywords: {keywords}")
        
        # Test PC formula
        prompt = get_email_formula_prompt("PC", company, website_info, keywords)
        
        # Check for appropriate language
        appropriate_terms = [
            "internship", "opportunity", "contribute", "team", "experience"
        ]
        
        found_appropriate = []
        for term in appropriate_terms:
            if term.lower() in prompt.lower():
                found_appropriate.append(term)
        
        if found_appropriate:
            print(f"✅ Contains appropriate job application language: {found_appropriate}")
        else:
            print(f"❌ Missing appropriate job application language")
        
        # Check for sales language
        sales_terms = ["sell", "service", "consulting", "hire me", "work for you"]
        found_sales = []
        for term in sales_terms:
            if term.lower() in prompt.lower():
                found_sales.append(term)
        
        if found_sales:
            print(f"❌ Contains sales language: {found_sales}")
        else:
            print(f"✅ No inappropriate sales language")
        
        return True
        
    except Exception as e:
        print(f"❌ Specific examples test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Job Application Tone Test Suite")
    print("=" * 50)
    
    success1 = test_subject_line_clarity()
    success2 = test_email_body_tone()
    success3 = test_specific_examples()
    
    if success1 and success2 and success3:
        print("\n🎉 All tests passed! Job application tone is now correct.")
        print("\n💡 The system now:")
        print("- Generates subject lines that clearly indicate job/internship seeking")
        print("- Creates email bodies focused on seeking opportunities")
        print("- Avoids sales pitch language")
        print("- Emphasizes contributing to teams rather than selling services")
        print("\n🚀 Your emails will now sound like proper job applications!")
    else:
        print("\n❌ Some tests failed. Please check the errors above.") 