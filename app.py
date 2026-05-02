# Radian Marketing Cold Email Automation
# This script automates the process of generating and sending personalized cold emails

import streamlit as st
st.set_page_config(page_title="Converzia", layout="wide")
import pandas as pd
import time
import google.generativeai as genai
import groq
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException  # For handling email errors
import email_validator # Checks if emails are valid
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re
import configparser

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv() 
except ImportError:
    pass

# ----------------------------
# 🔑 YOUR API KEYS
# ----------------------------
def load_config():
    ## configparser is a library that allows you to read and write configuration files. 
    config = configparser.ConfigParser()
    config.read('config.ini')
    return config

def get_secret(key):
    # First try Streamlit secrets
    try:
        return st.secrets[key]
    except Exception:
        pass
    
    # Then try environment variables (including from .env file)
    env_value = os.getenv(key)
    if env_value:
        return env_value
    
    # Finally try config.ini as fallback
    try:
        config = load_config()
        if key == "GEMINI_API_KEY":
            return config.get('gemini', 'api_key')
        elif key == "GROQ_API_KEY":
            return config.get('groq', 'api_key')
        elif key == "BREVO_API_KEY":
            return config.get('brevo', 'api_key')
        elif key == "SENDER_NAME":
            return config.get('sender', 'name')
        elif key == "SENDER_EMAIL":
            return config.get('sender', 'email')
        elif key == "HUBSPOT_TOKEN":
            return config.get('hubspot', 'token')
    except Exception:
        pass
    
    return None

GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
GROQ_API_KEY = get_secret("GROQ_API_KEY")
BREVO_API_KEY = get_secret("BREVO_API_KEY")
SENDER_NAME = get_secret("SENDER_NAME")
SENDER_EMAIL = get_secret("SENDER_EMAIL")
HUBSPOT_TOKEN = get_secret("HUBSPOT_TOKEN")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Configure Groq
groq_client = None

# Try multiple sources for API key
def get_groq_api_key():
    # 1. Try environment variable
    env_key = os.getenv('GROQ_API_KEY')
    if env_key and env_key.startswith('gsk_'):
        return env_key
    
    # 2. Try config file
    try:
        config = configparser.ConfigParser()
        config.read('config.ini')
        config_key = config.get('groq', 'api_key')
        if config_key and config_key.startswith('gsk_'):
            return config_key
    except Exception:
        pass
    
    # 3. No hardcoded fallback key
    return None

GROQ_API_KEY_FINAL = get_groq_api_key()
if GROQ_API_KEY_FINAL:
    print(f"Using Groq API key: {GROQ_API_KEY_FINAL[:20]}...")
else:
    print("⚠️ No Groq API key found in environment or config.ini")

try:
    groq_client = groq.Groq(api_key=GROQ_API_KEY_FINAL)
    print(f"✅ Groq client initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize Groq client: {e}")
    groq_client = None

# Configuration is a class that contains API keys and other configuration settings.

config = sib_api_v3_sdk.Configuration() #Creates a configuration object for the Brevo SDK.
config.api_key['api-key'] = BREVO_API_KEY # Set the API key in that SDK config
email_api = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(config)) 
#Constructs an API client for sending transactional emails using the configured API key.

# ----------------------------
# 📬 Email Validation
# ----------------------------
def is_valid_email_address(email):
    try:
        if isinstance(email, bytes):
            email = email.decode("utf-8")
        email_validator.validate_email(email)
        return True
    except email_validator.EmailNotValidError:
        return False

def is_role_based_email(email):
    role_keywords = ["info", "support", "admin", "contact", "sales", "team", "hello"]
    local_part = email.split("@")[0].lower()
    return any(local_part.startswith(role) for role in role_keywords)

# ----------------------------
# 🌐 Website Scraping for Personalization
# ----------------------------
def scrape_website_info(website_url):
    """Scrape website title, meta description, headings, CTAs, services, and visible text for ultra-personalization."""
    try:
        resp = requests.get(website_url, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.string.strip() if soup.title else ""
        meta_desc = ""
        desc_tag = soup.find("meta", attrs={"name": "description"})
        if desc_tag and desc_tag.get("content"):
            meta_desc = desc_tag["content"].strip()
        
        # Headings
        headings = [h.get_text(strip=True) for h in soup.find_all(['h1', 'h2', 'h3'])]
        
        # CTAs (buttons and links)
        ctas = []
        for tag in soup.find_all(['a', 'button']):
            text = tag.get_text(strip=True)
            if text and any(x in text.lower() for x in ['book', 'demo', 'contact', 'start', 'free', 'get', 'try', 'schedule', 'learn', 'talk', 'discover', 'see', 'buy', 'shop', 'order']):
                ctas.append(text)
        
        # Service/Product highlights (look for common section keywords)
        services = []
        for section in soup.find_all(['section', 'div']):
            if section.get('class') and any('service' in c.lower() or 'product' in c.lower() or 'feature' in c.lower() for c in section.get('class')):
                services.append(section.get_text(strip=True))
        
        # Visible paragraph text (limit for brevity)
        paragraphs = [p.get_text(strip=True) for p in soup.find_all('p') if len(p.get_text(strip=True)) > 40][:7]
        
        # Additional business context
        business_info = []
        
        # Look for business-related keywords
        business_keywords = ['about', 'mission', 'vision', 'company', 'team', 'story', 'values']
        for keyword in business_keywords:
            elements = soup.find_all(['div', 'section'], string=lambda text: text and keyword.lower() in text.lower())
            for element in elements:
                business_info.append(element.get_text(strip=True))
        
        # Look for technology stack hints
        tech_hints = []
        tech_keywords = ['react', 'node', 'python', 'javascript', 'aws', 'cloud', 'api', 'database', 'mobile', 'app']
        for keyword in tech_keywords:
            if keyword.lower() in resp.text.lower():
                tech_hints.append(keyword)
        
        # Compose comprehensive info
        info = {
            "title": title,
            "meta_desc": meta_desc,
            "headings": headings,
            "ctas": ctas,
            "services": services,
            "paragraphs": paragraphs,
            "business_info": business_info[:3],  # Limit to 3 items
            "tech_hints": tech_hints
        }
        return info
    except Exception as e:
        print(f"Website scraping failed for {website_url}: {e}")
        return {
            "title": "",
            "meta_desc": "",
            "headings": [],
            "ctas": [],
            "services": [],
            "paragraphs": [],
            "business_info": [],
            "tech_hints": []
        }

def get_tone_prompt(tone):
    # Tone map is dictionary that maps human tone to a prompt for AI to generate the email.
    tone_map = {
        "Professional": "Write in a highly professional, respectful, and polished tone.",
        "Humorous": "Write with clever, light humor that is appropriate for business, making the recipient smile.",
        "To the Point": "Be extremely concise, direct, and get straight to the value with no fluff.",
        "Friendly": "Use a warm, approachable, and friendly tone, as if writing to a peer.",
        "Direct Pitch": "Be direct and clear about the offer, with a confident, no-nonsense approach.",
        "Dark Humor": "Use witty, dark humor (but keep it professional and not offensive).",
        "Friendly Roast": "Use a playful, friendly roast style—lightly teasing but never disrespectful.",
    }
    return tone_map.get(tone, "Write in a natural, conversational, and human tone.")

def generate_ai_response(prompt, model_type="groq"):
    """Generate AI response using Groq"""
    if model_type == "groq":
        if not groq_client:
            raise Exception("❌ Groq client not initialized. Please check your API key in config.ini")
        
        try:
            response = groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="llama-3.1-8b-instant",  # Fast and efficient model
                max_tokens=1500,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"❌ Groq API Error: {e}")
    else:
        raise Exception("❌ Groq API not configured. Please set up your Groq API key in config.ini")

def analyze_company_pain_points(company, website_info, keywords):
    """Analyze company data to identify relevant pain points and challenges"""
    
    # Create a prompt to analyze the company's business and challenges
    analysis_prompt = f"""
Analyze this company's business and identify their most likely technical challenges:

COMPANY: {company}
WEBSITE INFO: {website_info}
KEYWORDS: {keywords}

Based on this information, identify:
1. What type of business is this? (e.g., SaaS, e-commerce, hardware, consulting, etc.)
2. What are their most likely technical challenges?
3. What would be most relevant to mention from Abhishek's experience?

Focus on:
- Development workflow challenges
- User experience improvements
- Data management needs
- Automation opportunities
- Growth and scaling challenges
- Content and marketing needs
- Leadership and team management

Provide a brief analysis in 2-3 sentences.
"""
    
    try:
        analysis = generate_ai_response(analysis_prompt, "groq")
        return analysis
    except Exception:
        return f"Company: {company}. Keywords: {keywords}"

def get_email_formula_prompt(formula_type, company, website_info, keywords):
    """Generate email content using specific psychological formulas"""
    
    # Analyze the company's pain points first
    company_analysis = analyze_company_pain_points(company, website_info, keywords)
    
    base_context = f"""
COMPANY CONTEXT:
- Company: {company}
- Website Info: {website_info}
- Keywords: {keywords}
- Company Analysis: {company_analysis}

ABHISHEK'S EXACT EMAIL FORMAT (STRICTLY FOLLOW THIS):
"Dear Sir/Ma'am,

I am Abhishek, a 4th-year undergraduate at IIIT Surat with hands-on experience in MERN stack, Next.js, and Python. My journey so far has been about learning by building. I developed a bulk mail automation tool, which I successfully sold to a US client for $700, and built Converzia, an AI-powered outreach agent that secured an $800 client with a 70% open rate. Alongside, I worked on projects like Splitr, a real-time expense management platform, and a CAC-Optimizer that reduced agency costs by 20% using ML and Meta/Google Ads APIs.

Beyond coding, I have nurtured an entrepreneurial mindset. As Chief Content Officer of Exploring Minds, I scaled the podcast to 82K+ subscribers, secured ₹20L in funding from Zerodha, and led community events with 1200+ participants. At IIIT Surat, I served as Media & Management Head of E-Cell Ruminate, mentoring 200+ students and co-leading our E-Summit, which brought together speakers and innovators.

What drives me most is a strong desire to learn, grow, and create impact. I believe this blend of technical expertise, product-building experience, and entrepreneurial leadership makes me well-positioned to contribute meaningfully as an intern at your organization.

Sincerely,
Abhishek"

IMPORTANT: Write EXACTLY in this format and style. Only change:
1. The company name if mentioned in the analysis
2. The specific role/position if mentioned in the keywords
3. Any company-specific details from the website analysis

Keep the exact structure, tone, and flow. This is a JOB APPLICATION email seeking internship opportunities.
"""
    
    if formula_type == "PC":
        return f"""
{base_context}

USE THE EXACT EMAIL FORMAT ABOVE. Only personalize by:
1. Adding company-specific details from the analysis if relevant
2. Mentioning specific role/position from keywords if available
3. Keeping the exact structure, tone, and flow

Write the email exactly as shown in the format above, with minimal personalization:
"""
    
    elif formula_type == "PEC":
        return f"""
{base_context}

USE THE EXACT EMAIL FORMAT ABOVE. Only personalize by:
1. Adding company-specific details from the analysis if relevant
2. Mentioning specific role/position from keywords if available
3. Keeping the exact structure, tone, and flow

Write the email exactly as shown in the format above, with minimal personalization:
"""
    
    elif formula_type == "PPC":
        return f"""
{base_context}

USE THE EXACT EMAIL FORMAT ABOVE. Only personalize by:
1. Adding company-specific details from the analysis if relevant
2. Mentioning specific role/position from keywords if available
3. Keeping the exact structure, tone, and flow

Write the email exactly as shown in the format above, with minimal personalization:
"""
    
    else:
        return f"""
{base_context}

USE THE EXACT EMAIL FORMAT ABOVE. Only personalize by:
1. Adding company-specific details from the analysis if relevant
2. Mentioning specific role/position from keywords if available
3. Keeping the exact structure, tone, and flow

Write the email exactly as shown in the format above, with minimal personalization:
"""

def get_professional_salutation(recipient_name, company):
    """Generate professional email salutations"""
    if recipient_name and recipient_name.strip().lower() not in ["", "none"]:
        return f"Dear {recipient_name.strip()},"
    elif company and company.strip():
        return f"Dear {company.strip()} Team,"
    else:
        return "Dear Sir/Ma'am,"

def get_professional_closing():
    """Generate professional email closings"""
    closings = [
        "Looking forward to your response. Thank you for your time and consideration.",
        "I appreciate your time and look forward to discussing this opportunity.",
        "Let me know a convenient time for a quick call. Thanks!",
        "I'm excited about the possibility of contributing to your team and look forward to hearing from you.",
        "Thank you for considering my application. I'm available for an interview at your convenience."
    ]
    return closings[0]  # Use the first one, or could be randomized

def generate_enhanced_subject_line(company, website, keywords, ai_model="groq"):
    """Generate enhanced subject lines using proven templates"""
    
    
    return "Application for SDE/Full Stack Developer Intern"

def generate_email(company, website, keywords, recipient_name=None, tone="Professional", ai_model="groq", formula_type="PC"):
    # Scrape in-depth website info
    info = scrape_website_info(website)
    website_info = (
        f"Website Title: {info['title']}\n"
        f"Meta Description: {info['meta_desc']}\n"
        f"Headings: {info['headings']}\n"
        f"CTAs: {info['ctas']}\n"
        f"Services/Products: {info['services']}\n"
        f"Sample Paragraphs: {info['paragraphs']}\n"
        f"Business Info: {info['business_info']}\n"
        f"Tech Stack Hints: {info['tech_hints']}"
    )
    tone_instruction = get_tone_prompt(tone)
    
    # Use the enhanced formula-based prompt
    prompt = get_email_formula_prompt(formula_type, company, website_info, keywords)
    
    # Add tone instruction and strict formatting requirements
    prompt += f"""

TONE INSTRUCTION: {tone_instruction}

CRITICAL FORMATTING REQUIREMENTS:
- Write EXACTLY in the format shown above
- Start with "Dear Sir/Ma'am,"
- Include all 3 paragraphs exactly as shown
- End with "Sincerely, Abhishek"
- Only personalize company-specific details if mentioned in analysis
- Keep the exact structure, tone, and flow
- DO NOT include any template language or explanatory text
- DO NOT include multiple options or choices
- Write the complete email exactly as shown in the format above

Write the complete email now using the exact format above:"""
    try:
        result = generate_ai_response(prompt, ai_model)
    except Exception as e:
        raise e

    # Remove any leading/trailing whitespace and ensure sign-off is only 'Abhishek Tiwari'
    body = result
    
    # If multiple options are detected, keep only the first one
    lines = body.split('\n')
    cleaned_lines = []
    found_first_option = False
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Skip lines that are clearly option headers
        if re.match(r'^(Option|Choice)\s*\d+', line, re.IGNORECASE):
            continue
            
        # If we find a line that starts with "Here are" or similar, skip it
        if re.match(r'^Here are.*options', line, re.IGNORECASE):
            continue
            
        # If this looks like the start of an email (starts with "I"), keep it
        if line.startswith('I ') and not found_first_option:
            found_first_option = True
            cleaned_lines.append(line)
        elif found_first_option:
            # Keep subsequent lines until we hit another option or template text
            if re.match(r'^(Option|Choice)\s*\d+', line, re.IGNORECASE):
                break
            if re.match(r'^Here are.*options', line, re.IGNORECASE):
                break
            cleaned_lines.append(line)
    
    # If we found content, use it; otherwise use the original
    if cleaned_lines:
        body = '\n'.join(cleaned_lines)
    # Remove any subject line if present
    body = re.sub(r"^subject:.*$", "", body, flags=re.IGNORECASE | re.MULTILINE).strip()
    # Remove any lines starting with '#' (comments)
    body = "\n".join([line for line in body.splitlines() if not line.strip().startswith('#')])
    # Remove any opt-out or STOP language
    body = re.sub(r"If this isn.?t for you.*STOP.*", "", body, flags=re.IGNORECASE)
    body = re.sub(r"If this isn.?t for you.*", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Reply STOP.*", "", body, flags=re.IGNORECASE)
    # Remove any template text or instructions that might have been included
    body = re.sub(r"Here is a highly personalized job application email for Abhishek Tiwari[^:]*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here is a personalized job application email for Abhishek Tiwari[^:]*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here is a personalized email for Abhishek Tiwari[^:]*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here is the ultra-personalized job application[^:]*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here is the email[^:]*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Email[^:]*:", "", body, flags=re.IGNORECASE)
    
    # Remove multiple options and template text
    body = re.sub(r"Here are (three|multiple|several|some) options? for.*?:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here are (three|multiple|several|some) options?:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Option \d+:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"^\s*(Option|Choice)\s*\d*\s*[:.]?\s*", "", body, flags=re.IGNORECASE | re.MULTILINE)
    body = re.sub(r"Please let me know if you'd like me to make any changes!", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Please let me know if you'd like me to make any changes", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Let me know if you'd like me to make any changes", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Let me know if you'd like any changes", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Please let me know if you'd like any changes", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here are.*?options.*?:", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"Here are.*?choices.*?:", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"^[-\s]*$", "", body, flags=re.MULTILINE)  # Remove empty lines with just dashes or spaces
    # Remove any remaining template text
    body = re.sub(r"tailored to the.*roles at.*:", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Attachments:.*", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Signature:.*", "", body, flags=re.IGNORECASE)
    # Remove any standalone template phrases
    body = re.sub(r"Here is the ultra-personalized job application", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Here is the personalized job application", "", body, flags=re.IGNORECASE)
    # Remove explanatory text and notes
    body = re.sub(r"Note:.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"\(Waiting for.*\)", "", body, flags=re.IGNORECASE)
    body = re.sub(r"The email content.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"showcasing.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"highlighting.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"The FOMO trigger.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"The email is.*", "", body, flags=re.IGNORECASE | re.DOTALL)
    # Ensure sign-off is only 'Abhishek Tiwari' with contact info
    body = re.sub(r"(?i)(best regards|regards|cheers|thanks|thank you|sincerely|warmly|kind regards)[^\n]*", "", body)
    
    # Always add the signature with contact info
    body = body.rstrip()
    if not body.endswith("Abhishek Tiwari"):
        body += "\n\nAbhishek Tiwari\nLinkedIn: https://www.linkedin.com/in/abhishek-tiwari-599546244\nGitHub: https://github.com/aksghgf"
    else:
        # If Abhishek Tiwari is already there, just add the contact info
        body += "\nLinkedIn: https://www.linkedin.com/in/abhishek-tiwari-599546244\nGitHub: https://github.com/aksghgf"

    # Clean up any duplicate greetings in the body
    # Remove common greeting patterns that might be duplicated
    body = re.sub(r'^(Hey|Dear|Hello)\s+[^,\n]+,?\s*(Hey|Dear|Hello)\s+[^,\n]+,?', r'\1 \2', body, flags=re.IGNORECASE | re.MULTILINE)
    
    # Remove any existing greeting from the body (including the recipient name)
    body = re.sub(r'^(Hey|Dear|Hello)\s+[^,\n]+,?\s*', '', body, flags=re.IGNORECASE | re.MULTILINE)
    # Also remove any standalone recipient names that might be left
    body = re.sub(r'^[A-Za-z]+,?\s*$', '', body, flags=re.MULTILINE)
    
    # Use professional salutation
    greeting = get_professional_salutation(recipient_name, company)
    
    # Add the proper greeting at the top
    body = f"{greeting}\n\n{body.strip()}"

    # Add professional closing
    closing = get_professional_closing()
    body += f"\n\n{closing}"
    
    # Generate enhanced subject line
    subject = generate_enhanced_subject_line(company, website, keywords, ai_model)
    
    return subject, body

def generate_followup_email(company, website, keywords, prev_subject, prev_body, recipient_name=None, tone="Professional", ai_model="groq"):
    # Scrape website info for personalization
    info = scrape_website_info(website)
    website_info = f"Website Title: {info['title']}\nMeta Description: {info['meta_desc']}" if (info['title'] or info['meta_desc']) else "No website info found."
    tone_instruction = get_tone_prompt(tone)
    prompt = f"""
You are a skilled job application follow-up email writer. Write a simple, friendly, and quick follow-up email for Abhishek Tiwari's job application, referencing the previous subject line: "{prev_subject}". 

ABHISHEK TIWARI'S KEY HIGHLIGHTS:
- Computer Science student at IIIT Surat (CGPA: 7.37)
- Freelance Web Developer with AI/ML experience
- Built Converzia (AI email automation) - secured $800 client, 70% open rate
- Chief Content Officer at Exploring Minds podcast (82K+ subscribers)
- Led E-Cell Ruminate, mentored 200+ students, organized 1200+ participant events
- Skills: MERN, Next.js, Python, JavaScript, AWS, Machine Learning
- Achievements: Scaled podcast to 82K+ subscribers, secured Rs 20L funding from Zerodha

========================
INSTRUCTIONS
========================
- The subject line should be a natural, non-spammy follow-up referencing the previous job application, e.g., "Quick follow-up: {prev_subject}" or "Checking in on my application – {company}".
- The email body should be short (3-5 sentences), easy to read, and polite.
- Remind the HR recipient about the previous job application email and ask if they had a chance to review it.
- Offer to provide additional information, portfolio, or schedule a call.
- Mention continued interest in the opportunity and availability for interviews.
- Reference specific skills or achievements that would be valuable to the company.
- Use a warm, professional tone.
- No emojis, no hype, no opt-out language.
- Always sign off as "Abhishek Tiwari".

========================
TONE INSTRUCTION
========================
{tone_instruction}

========================
INPUTS
========================
Company: {company}
Website: {website}
Keywords: {keywords}
Website Info (scraped): {website_info}
Previous Email Subject: {prev_subject}

========================
OUTPUT FORMAT
========================
Subject: <short, natural follow-up subject>
Body:

<the full email body, signed "Abhishek Tiwari">
"""
    try:
        result = generate_ai_response(prompt, ai_model)
    except Exception as e:
        raise e

    # Extract subject and body, ensuring subject is not duplicated in the body
    subject = ""
    body = ""
    lines = result.splitlines()
    found_subject = False
    found_body = False
    body_lines = []

    for line in lines:
        if not found_subject and line.lower().startswith("subject:"):
            subject = line.split(":", 1)[1].strip()
            found_subject = True
        elif line.lower().startswith("body:"):
            found_body = True
            continue  # skip the "Body:" line itself
        elif found_body:
            body_lines.append(line)

    # If subject/body not found, use fixed follow-up subject
    if not subject:
        subject = "Quick Follow-up: Application for SDE/Full Stack Developer Intern"
    if not body_lines:
        # fallback: use everything except subject line
        body_lines = [l for l in lines if not l.lower().startswith("subject:") and not l.lower().startswith("body:")]

    # Only include lines that do NOT start with '#'
    body_lines = [line for line in body_lines if not line.strip().startswith('#')]
    body = "\n".join(body_lines).strip()

    # Remove subject line if it accidentally appears at the top of the body
    if body.lower().startswith(subject.lower()):
        body = body[len(subject):].lstrip(" :\n")

    # --- Remove LLM-generated greeting at the top ---
    body = re.sub(r"^(hey|hi|hello)[^\n]*,?\s*\n+", "", body, flags=re.IGNORECASE)

    # --- Remove emojis from the body ---
    body = re.sub(r"[^\w\s,.!?@%&:;\"'()\[\]\-\/\n]", "", body)

    # --- Remove numbered/bullet formatting at the start of lines ---
    body = re.sub(r"^\s*[\-\*\d]+\s*[:.\)]\s*", "", body, flags=re.MULTILINE)

    # --- Split into short paragraphs (1–2 sentences per paragraph) ---
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    paragraphs = []
    current = ""
    for line in lines:
        if current:
            current += " " + line
        else:
            current = line
        # If the line ends with a period/question mark/exclamation, treat as paragraph end
        if current and current[-1] in ".!?":
            paragraphs.append(current.strip())
            current = ""
    if current:
        paragraphs.append(current.strip())
    body = "\n\n".join(paragraphs)

    # --- Add greeting at the top ---
    if recipient_name and recipient_name.strip().lower() not in ["", "none"]:
        greeting = f"Hey {recipient_name.strip()},"
    elif company and company.strip():
        greeting = f"Hey {company.strip()},"
    elif website and website.strip():
        domain = re.sub(r"https?://(www\.)?", "", website.strip(), flags=re.IGNORECASE)
        domain = domain.split("/")[0]
        greeting = f"Hey {domain},"
    else:
        greeting = "Hey there,"

    body = f"{greeting}\n\n{body}"

    # --- Remove any opt-out or STOP language ---
    body = re.sub(r"If this isn.?t for you.*STOP.*", "", body, flags=re.IGNORECASE)
    body = re.sub(r"If this isn.?t for you.*", "", body, flags=re.IGNORECASE)
    body = re.sub(r"Reply STOP.*", "", body, flags=re.IGNORECASE)

    # --- Ensure sign-off is only "Abhishek Tiwari" ---
    # Remove any other sign-off and append "Abhishek Tiwari" if not present
    body = re.sub(r"(?i)(best regards|regards|cheers|thanks|thank you|sincerely|warmly|kind regards)[^\n]*", "", body)
    if not re.search(r"\bAbhishek Tiwari\b\s*$", body):
        body = body.rstrip() + "\n\nAbhishek Tiwari"

    return subject, body

# ----------------------------
# Send Email
# ----------------------------
def send_email(to_email, to_name, subject, body, resume_data=None, resume_filename=None):
    email_data = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email, "name": to_name}],
        sender={"email": SENDER_EMAIL, "name": SENDER_NAME},
        subject=subject,
        html_content=body.replace("\n", "<br>")
    )
    
    # Add resume attachment if provided
    if resume_data and resume_filename:
        import base64
        # Convert resume data to base64 for Brevo API
        resume_base64 = base64.b64encode(resume_data).decode('utf-8')
        email_data.attachment = [{
            "content": resume_base64,
            "name": resume_filename
        }]
    
    return email_api.send_transac_email(email_data)

def upsert_hubspot_contact(email, firstname, lastname, company, website, keywords):
    url = "https://api.hubapi.com/crm/v3/objects/contacts"
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "properties": {
            "email": email,
            "firstname": firstname,
            "lastname": lastname,
            "company": company,
            "website": website
            # "notes": keywords  # <-- REMOVE THIS LINE
        }
    }
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 409:  # Contact exists, update it
        # Find contact ID
        search_url = "https://api.hubapi.com/crm/v3/objects/contacts/search"
        search_data = {
            "filterGroups": [{
                "filters": [{
                    "propertyName": "email",
                    "operator": "EQ",
                    "value": email
                }]
            }]
        }
        search_resp = requests.post(search_url, headers=headers, json=search_data)
        if search_resp.ok:
            results = search_resp.json().get("results", [])
            if results:
                contact_id = results[0]["id"]
                update_url = f"https://api.hubapi.com/crm/v3/objects/contacts/{contact_id}"
                requests.patch(update_url, headers=headers, json={"properties": data["properties"]})
    return response

def add_hubspot_note(email, subject, body):
    # Find contact by email
    search_url = "https://api.hubapi.com/crm/v3/objects/contacts/search"
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }
    search_data = {
        "filterGroups": [{
            "filters": [{
                "propertyName": "email",
                "operator": "EQ",
                "value": email
            }]
        }]
    }
    search_resp = requests.post(search_url, headers=headers, json=search_data)
    if search_resp.ok:
        results = search_resp.json().get("results", [])
        if results:
            contact_id = results[0]["id"]
            # Create note with correct association structure
            note_url = "https://api.hubapi.com/crm/v3/objects/notes"
            note_data = {
                "properties": {
                    "hs_note_body": f"Subject: {subject}\n\n{body}"
                },
                "associations": [
                    {
                        "to": {
                            "id": contact_id
                        },
                        "types": [
                            {
                                "associationCategory": "HUBSPOT_DEFINED",
                                "associationTypeId": 1
                            }
                        ]
                    }
                ]
            }
            note_resp = requests.post(note_url, headers=headers, json=note_data)
            if not note_resp.ok:
                print("Failed to create note:", note_resp.status_code, note_resp.text)
            else:
                print("Note created:", note_resp.json())
        else:
            print("Contact not found for note association.")
    else:
        print("Failed to search contact for note:", search_resp.status_code, search_resp.text)

def add_to_schedule(email_type, send_time, company, website, email, keywords, name, subject=None, body=None):
    """
    Placeholder function for scheduling emails.
    In production, this should add the email to a database, queue, or scheduling system.
    For now, it just prints the scheduled email.
    """
    print(f"Scheduled {email_type} email to {email} at {send_time}")
    print(f"Company: {company}, Website: {website}, Name: {name}, Keywords: {keywords}")
    if subject:
        print(f"Subject: {subject}")
    if body:
        print(f"Body: {body[:100]}...")  # Print first 100 chars

def process_tracking_and_schedule_followups(tracking_df, leads_df, days_delay=2):
    """Schedule advanced follow-ups based on open tracking."""
    tracking = tracking_df

    # Use 'st_text' column for open detection (case-insensitive, e.g. "Opened", "First open")
    opened_emails = set(tracking[tracking['st_text'].str.contains('open', case=False, na=False)]['email'])
    all_emails = set(leads_df['email'])
    not_opened_emails = all_emails - opened_emails

    # Schedule for opened (but not replied)
    for email in opened_emails:
        row = leads_df[leads_df['email'] == email]
        if row.empty:
            continue
        row = row.iloc[0]
        company = str(row.get("co_name", "")).strip()
        website = str(row.get("website", "")).strip()
        keywords = str(row.get("keywords", "")).strip()
        name = str(row.get("Name", company)).strip()
        prev_subject, prev_body = generate_email(company, website, keywords, name, "Professional", "groq", "PC")
        # Schedule a highly personalized follow-up
        send_time = (datetime.now() + timedelta(days=days_delay)).isoformat()
        add_to_schedule("followup", send_time, company, website, email, keywords, name, prev_subject, prev_body)

    # Schedule for not opened
    for email in not_opened_emails:
        row = leads_df[leads_df['email'] == email]
        if row.empty:
            continue
        row = row.iloc[0]
        company = str(row.get("co_name", "")).strip()
        website = str(row.get("website", "")).strip()
        keywords = str(row.get("keywords", "")).strip()
        name = str(row.get("Name", company)).strip()
        # Generate a new subject and body with a different hook
        prev_subject, prev_body = generate_email(company, website, keywords, name, "Professional", "groq", "PC")
        send_time = (datetime.now() + timedelta(days=days_delay)).isoformat()
        add_to_schedule("initial", send_time, company, website, email, keywords, name)

# ----------------------------
# 🖥️ Streamlit UI
# ----------------------------
st.title("📬 Converzia: Job Application Email Automation")
st.markdown("Upload your target companies CSV and let AI generate personalized job application emails to HR professionals.")

# --- Groq AI Model Configuration ---
if not GROQ_API_KEY or GROQ_API_KEY == "YOUR_NEW_GROQ_API_KEY_HERE":
    st.error("❌ Groq API key not configured. Please update your Groq API key in config.ini")
    st.info("💡 Get your free Groq API key from: https://console.groq.com/")
    st.stop()

# Set Groq as the default and only option
ai_model = "groq"
st.success("✅ Using Groq AI for email generation (Ultra-fast & Cost-effective)")

# Email Formula Selection
st.markdown("### 🎯 Email Formula Selection")
formula_options = [
    ("PC", "PC Formula (Pain + Call to Action) - Identify pain point and offer immediate solution"),
    ("PEC", "PEC Formula (Pain/Desire + Evidence + CTA) - Address challenge, provide evidence, clear CTA"),
    ("PPC", "PPC Formula (Pain + Partial Solution + CTA) - Highlight pain, offer teaser, prompt engagement")
]
formula_type = st.selectbox(
    "Select email formula for psychological persuasion:",
    options=[opt[0] for opt in formula_options],
    format_func=lambda x: next(opt[1] for opt in formula_options if opt[0] == x),
    index=0
)

# Tone Selection
tone_options = [
    "Professional",
    "Humorous",
    "To the Point",
    "Friendly",
    "Direct Pitch",
    "Dark Humor",
    "Friendly Roast"
]
tone = st.selectbox("Select the tone/style of email to generate:", tone_options, index=0)

# --- Add Quick Access Buttons ---
col1, col2 = st.columns(2)
with col1:
    st.markdown(
        '<a href="https://app-smtp.brevo.com/statistics" target="_blank">'
        '<button style="background-color:#2563eb;color:white;padding:8px 18px;border:none;border-radius:5px;font-size:16px;cursor:pointer;">📊 Statistics</button>'
        '</a>',
        unsafe_allow_html=True
    )
with col2:
    st.markdown(
        '<a href="https://www.hubspot.com/" target="_blank">'
        '<button style="background-color:#10b981;color:white;padding:8px 18px;border:none;border-radius:5px;font-size:16px;cursor:pointer;">🗂️ CRM (HubSpot)</button>'
        '</a>',
        unsafe_allow_html=True
    )

# --- Resume Upload Section ---
st.markdown("### 📄 Resume Upload")
resume_file = st.file_uploader("Upload your Resume (PDF)", type="pdf", help="Upload your resume to attach to job application emails")

if resume_file:
    st.success(f"✅ Resume uploaded: {resume_file.name}")
    st.info("📎 Resume will be automatically attached to all job application emails")
    # Store resume file for later use in email sending
    resume_data = resume_file.read()
    resume_filename = resume_file.name
else:
    st.info("💡 Upload your resume to include it in job application emails")
    resume_data = None
    resume_filename = None

# --- CSV Upload Section ---
st.markdown("### 📊 Target Companies")
file = st.file_uploader("📁 Upload CSV (required: co_name, email | optional: website, keywords, Name) - Target companies for job applications", type="csv")

if file:
    try:
        # Try UTF-8 first
        df = pd.read_csv(file, encoding='utf-8')
        st.success(f"✅ Loaded {len(df)} leads from file (UTF-8 encoding).")
    except UnicodeDecodeError:
        try:
            # Try with latin-1 encoding
            file.seek(0)  # Reset file pointer
            df = pd.read_csv(file, encoding='latin-1')
            st.success(f"✅ Loaded {len(df)} leads from file (latin-1 encoding).")
        except UnicodeDecodeError:
            try:
                # Try with cp1252 encoding (Windows default)
                file.seek(0)  # Reset file pointer
                df = pd.read_csv(file, encoding='cp1252')
                st.success(f"✅ Loaded {len(df)} leads from file (cp1252 encoding).")
            except UnicodeDecodeError:
                try:
                    # Last resort - try with errors='ignore'
                    file.seek(0)  # Reset file pointer
                    df = pd.read_csv(file, encoding='utf-8', errors='ignore')
                    st.warning(f"⚠️ Loaded {len(df)} leads from file (with encoding errors ignored). Some special characters may be missing.")
                except Exception as e:
                    st.error(f"❌ Failed to read CSV file: {e}")
                    st.info("💡 Try saving your CSV file with UTF-8 encoding in Excel or Google Sheets.")
                    df = None
    
    if df is not None:
        # Check for required columns
        required_columns = ['co_name', 'email']  # Only company name and email are required
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            st.error(f"❌ Missing required columns: {missing_columns}")
            st.info("💡 Your CSV must have at least: co_name, email. Optional: website, keywords, Name")
        else:
            # Handle optional columns with defaults
            if 'website' not in df.columns:
                df['website'] = ''  # Default empty website
            if 'keywords' not in df.columns:
                df['keywords'] = ''  # Default empty keywords
            if 'Name' not in df.columns:
                df['Name'] = ''  # Default empty name
            
            st.info(f"📋 Found columns: {list(df.columns)}")
            st.info(f"📊 Total rows: {len(df)}")
            st.info("💡 Optional columns (website, keywords, Name) will use defaults if missing")

    if df is not None:
        start = st.number_input("Start index", 0, len(df)-1, value=0)
        end = st.number_input("End index", start+1, len(df), value=min(len(df), start+10))

        if st.button("🚀 Start Sending Job Application Emails"):
            skipped = []
            total = end - start
            sent_count = 0
            progress = st.progress(0)
            status_text = st.empty()
            time_per_email = 1.5  # seconds per email (adjust if needed)
            start_time = time.time()

            for idx, i in enumerate(range(start, end), 1):
                row = df.iloc[i]
                company = str(row.get("co_name", "")).strip()
                website = str(row.get("website", "")).strip()
                email = str(row.get("email", "")).strip()
                keywords = str(row.get("keywords", "")).strip()
                name = str(row.get("Name", "")).strip()
                
                # If no name provided, use company name or default to "Sir/Ma'am"
                if not name or name.lower() in ["", "none"]:
                    if company and company.strip():
                        name = company.strip()
                    else:
                        name = "Sir/Ma'am"

                if not email or not is_valid_email_address(email):
                    skipped.append((i, email, "Invalid email"))
                    continue

                st.markdown(f"#### ✉️ Sending to {name} ({email})")

                try:
                    subject, body = generate_email(company, website, keywords, name, tone, ai_model, formula_type)
                    st.code(f"Subject: {subject}", language="text")
                    st.code(body, language="markdown")

                    send_email(email, name, subject, body, resume_data, resume_filename)

                    # --- HubSpot Integration ---
                    first_name = name.split()[0] if name else ""
                    last_name = " ".join(name.split()[1:]) if len(name.split()) > 1 else ""
                    upsert_hubspot_contact(email, first_name, last_name, company, website, keywords)
                    add_hubspot_note(email, subject, body)
                    # --- End HubSpot Integration ---

                    sent_count += 1
                    elapsed = time.time() - start_time
                    emails_left = total - sent_count
                    est_time_left = emails_left * time_per_email
                    status_text.info(
                        f"Sent: {sent_count}/{total} | Left: {emails_left} | "
                        f"Estimated time left: {int(est_time_left)}s"
                    )
                    progress.progress(sent_count / total)
                    st.success(f"✅ Sent to {email}")
                except ApiException as e:
                    st.error(f"❌ Brevo API Error: {e}")
                    skipped.append((i, email, "Brevo error"))
                except Exception as e:
                    st.error(f"❌ AI/General Error: {e}")
                    skipped.append((i, email, "General error"))

                time.sleep(time_per_email)  # avoid rate limits

            st.balloons()
            st.success("✅ All job application emails processed!")

            if skipped:
                st.warning(f"⚠️ Skipped {len(skipped)} emails.")
                st.dataframe(pd.DataFrame(skipped, columns=["Row", "Email", "Reason"]))
        
        if st.button("🔁 Send Job Application Follow-ups"):
            skipped = []
            for i in range(start, end):
                row = df.iloc[i]
                company = str(row.get("co_name", "")).strip()
                website = str(row.get("website", "")).strip()
                email = str(row.get("email", "")).strip()
                keywords = str(row.get("keywords", "")).strip()
                name = str(row.get("Name", "")).strip()
                
                # If no name provided, use company name or default to "Sir/Ma'am"
                if not name or name.lower() in ["", "none"]:
                    if company and company.strip():
                        name = company.strip()
                    else:
                        name = "Sir/Ma'am"

                if not email or not is_valid_email_address(email):
                    skipped.append((i, email, "Invalid email"))
                    continue

                st.markdown(f"#### 🔁 Sending follow-up to {name} ({email})")

                try:
                    # Generate the original email to use as context for the follow-up
                    prev_subject, prev_body = generate_email(company, website, keywords, name, tone, ai_model, formula_type)
                    subject, body = generate_followup_email(company, website, keywords, prev_subject, prev_body, name, tone, ai_model)
                    st.code(f"Subject: {subject}", language="text")
                    st.code(body, language="markdown")

                    send_email(email, name, subject, body, resume_data, resume_filename)
                    upsert_hubspot_contact(email, name, "", company, website, keywords)  # Add contact to HubSpot
                    add_hubspot_note(email, subject, body)  # Add note in HubSpot
                    st.success(f"✅ Follow-up sent to {email}")
                except ApiException as e:
                    st.error(f"❌ Brevo API Error: {e}")
                    skipped.append((i, email, "Brevo error"))
                except Exception as e:
                    st.error(f"❌ AI/General Error: {e}")
                    skipped.append((i, email, "General error"))

                time.sleep(1.5)  # avoid rate limits

            st.balloons()
            st.success("✅ All job application follow-ups processed!")

            if skipped:
                st.warning(f"⚠️ Skipped {len(skipped)} emails.")
                st.dataframe(pd.DataFrame(skipped, columns=["Row", "Email", "Reason"]))
else:
    st.info("Please upload a CSV to begin.")

# --- ADVANCED FOLLOW-UP: TRACKING CSV ONLY ---
st.markdown("---")
st.header("📊 Advanced Follow-up: Upload Open/Click Tracking CSV (No Leads CSV Needed)")
tracking_file = st.file_uploader(
    "📊 Upload Open/Click Tracking CSV (columns: st_text, ts, sub, frm, email, tag, mid, link)",
    type="csv",
    key="tracking_csv_only"
)

if tracking_file is not None:
    tracking_df = pd.read_csv(tracking_file)
    st.success(f"Loaded {len(tracking_df)} rows from tracking CSV.")

    st.subheader("Select Range for Advanced Follow-up")
    start_adv = st.number_input(
        "Start index (Advanced Follow-up)", 0, len(tracking_df)-1, value=0, key="start_adv_tracking"
    )
    end_adv = st.number_input(
        "End index (Advanced Follow-up)", start_adv+1, len(tracking_df), value=min(len(tracking_df), start_adv+10), key="end_adv_tracking"
    )

    if st.button("📈 Send Follow-ups Based on Tracking CSV Only"):
        skipped = []
        sent_count = 0
        progress = st.progress(0)
        status_text = st.empty()
        total = end_adv - start_adv
        for idx, i in enumerate(range(start_adv, end_adv), 1):
            row = tracking_df.iloc[i]
            email = str(row.get("email", "")).strip()
            subject_base = str(row.get("sub", "")).strip()
            name = str(row.get("Name", "")).strip()
            if not name or name.lower() in ["", "none"]:
                name = "Sir/Ma'am"  # Default to Sir/Ma'am if no name provided

            if not email or not is_valid_email_address(email):
                skipped.append((i, email, "Invalid email"))
                continue

            prev_subject = subject_base
            prev_body = ""

            # Use fixed subject line for advanced follow-up
            subject = "Quick Follow-up: Application for SDE/Full Stack Developer Intern"
            _, body = generate_followup_email("", "", "", prev_subject, prev_body, name, tone, ai_model)

            st.markdown(f"#### 📧 Sending follow-up to {email}")
            st.code(f"Subject: {subject}", language="text")
            st.code(body, language="markdown")

            try:
                send_email(email, name, subject, body, resume_data, resume_filename)
                sent_count += 1
                status_text.info(f"Sent: {sent_count}/{total}")
                progress.progress(sent_count / total)
                st.success(f"✅ Sent to {email}")
            except Exception as e:
                st.error(f"❌ Error sending to {email}: {e}")
                skipped.append((i, email, str(e)))
            time.sleep(1.5)  # avoid rate limits

        st.balloons()
        st.success("✅ All advanced follow-up emails processed!")
        if skipped:
            st.warning(f"⚠️ Skipped {len(skipped)} emails.")
            st.dataframe(pd.DataFrame(skipped, columns=["Row", "Email", "Reason"]))