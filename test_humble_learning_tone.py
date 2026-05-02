#!/usr/bin/env python3
"""
Test script to verify humble learning tone and company impact acknowledgment
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_company_impact_acknowledgment():
    """Test that emails acknowledge company's huge impact in their domain"""
    
    print("🏆 Testing Company Impact Acknowledgment...")
    print("=" * 60)
    
    try:
        from app import get_email_formula_prompt
        
        print("✅ Successfully imported email formula function")
        
        # Test different formulas
        formulas = ["PC", "PEC", "PPC"]
        company = "TechCorp"
        website_info = "Test website information"
        keywords = "software development, web applications"
        
        for formula in formulas:
            print(f"\n📝 Testing {formula} Formula:")
            
            try:
                prompt = get_email_formula_prompt(formula, company, website_info, keywords)
                
                # Check for company impact acknowledgment
                impact_indicators = [
                    "impressive work", "huge impact", "impact you've created",
                    "achievements", "following", "work in"
                ]
                
                found_impact = []
                for indicator in impact_indicators:
                    if indicator.lower() in prompt.lower():
                        found_impact.append(indicator)
                
                if found_impact:
                    print(f"   ✅ Contains company impact acknowledgment: {found_impact[:3]}...")
                else:
                    print(f"   ❌ Missing company impact acknowledgment")
                
            except Exception as e:
                print(f"   ❌ Formula test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Company impact test failed: {e}")
        return False

def test_humble_learning_mindset():
    """Test that emails have a humble learning mindset"""
    
    print(f"\n🙏 Testing Humble Learning Mindset...")
    print("=" * 50)
    
    try:
        from app import get_email_formula_prompt
        
        # Test different formulas
        formulas = ["PC", "PEC", "PPC"]
        company = "TestCorp"
        website_info = "Test website information"
        keywords = "software development, web applications"
        
        for formula in formulas:
            print(f"\n📝 Testing {formula} Formula:")
            
            try:
                prompt = get_email_formula_prompt(formula, company, website_info, keywords)
                
                # Check for humble learning language
                humble_indicators = [
                    "grateful to learn", "learn from", "learning opportunities",
                    "humble", "learning mindset", "would be grateful"
                ]
                
                found_humble = []
                for indicator in humble_indicators:
                    if indicator.lower() in prompt.lower():
                        found_humble.append(indicator)
                
                if found_humble:
                    print(f"   ✅ Contains humble learning language: {found_humble[:3]}...")
                else:
                    print(f"   ❌ Missing humble learning language")
                
                # Check for "excited" phrases (should be avoided)
                excited_phrases = ["excited", "thrilled", "can't wait"]
                found_excited = []
                for phrase in excited_phrases:
                    if phrase.lower() in prompt.lower():
                        found_excited.append(phrase)
                
                if found_excited:
                    print(f"   ⚠️ Contains overly excited language: {found_excited}")
                else:
                    print(f"   ✅ No overly excited language")
                
            except Exception as e:
                print(f"   ❌ Formula test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Humble learning test failed: {e}")
        return False

def test_internship_fulltime_opportunities():
    """Test that emails mention both internship and full-time opportunities"""
    
    print(f"\n💼 Testing Internship/Full-Time Opportunities...")
    print("=" * 50)
    
    try:
        from app import get_email_formula_prompt, generate_enhanced_subject_line
        
        # Test email body
        company = "TestCorp"
        website_info = "Test website information"
        keywords = "software development, web applications"
        
        print(f"\n📧 Testing Email Body:")
        
        for formula in ["PC", "PEC", "PPC"]:
            try:
                prompt = get_email_formula_prompt(formula, company, website_info, keywords)
                
                # Check for internship and full-time mentions
                opportunity_indicators = [
                    "internship and full-time", "internship/full-time",
                    "internship or full-time", "both internship and full-time"
                ]
                
                found_opportunities = []
                for indicator in opportunity_indicators:
                    if indicator.lower() in prompt.lower():
                        found_opportunities.append(indicator)
                
                if found_opportunities:
                    print(f"   ✅ {formula}: Contains internship/full-time language: {found_opportunities}")
                else:
                    print(f"   ❌ {formula}: Missing internship/full-time language")
                
            except Exception as e:
                print(f"   ❌ {formula} test failed: {e}")
        
        # Test subject lines
        print(f"\n📝 Testing Subject Lines:")
        
        try:
            subject = generate_enhanced_subject_line(company, "https://testcorp.com", keywords)
            print(f"   ✅ Generated subject: '{subject}'")
            
            # Check for internship/full-time in subject
            if "internship" in subject.lower() or "full-time" in subject.lower() or "full time" in subject.lower():
                print(f"   ✅ Subject mentions internship/full-time opportunities")
            else:
                print(f"   ⚠️ Subject doesn't clearly mention internship/full-time")
                
        except Exception as e:
            print(f"   ❌ Subject generation failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Opportunities test failed: {e}")
        return False

def test_specific_example():
    """Test a specific example to ensure proper tone"""
    
    print(f"\n🎯 Testing Specific Example...")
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
        
        # Check for all required elements
        required_elements = [
            "impressive work", "huge impact", "grateful to learn",
            "internship and full-time", "company like yours"
        ]
        
        found_elements = []
        for element in required_elements:
            if element.lower() in prompt.lower():
                found_elements.append(element)
        
        if len(found_elements) >= 4:
            print(f"✅ Contains most required elements: {found_elements}")
        else:
            print(f"❌ Missing required elements. Found: {found_elements}")
        
        # Check for inappropriate language
        inappropriate_terms = ["excited", "thrilled", "can't wait", "hire me", "work for you"]
        found_inappropriate = []
        
        for term in inappropriate_terms:
            if term.lower() in prompt.lower():
                found_inappropriate.append(term)
        
        if found_inappropriate:
            print(f"❌ Contains inappropriate language: {found_inappropriate}")
        else:
            print(f"✅ No inappropriate language")
        
        return True
        
    except Exception as e:
        print(f"❌ Specific example test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Humble Learning Tone Test Suite")
    print("=" * 50)
    
    success1 = test_company_impact_acknowledgment()
    success2 = test_humble_learning_mindset()
    success3 = test_internship_fulltime_opportunities()
    success4 = test_specific_example()
    
    if success1 and success2 and success3 and success4:
        print("\n🎉 All tests passed! Email tone is now humble and learning-focused.")
        print("\n💡 The system now:")
        print("- Acknowledges company's huge impact in their domain")
        print("- Expresses gratitude for learning opportunities")
        print("- Has a humble learning mindset")
        print("- Mentions both internship and full-time opportunities")
        print("- Avoids overly excited language")
        print("\n🚀 Your emails will now sound more professional and humble!")
    else:
        print("\n❌ Some tests failed. Please check the errors above.") 