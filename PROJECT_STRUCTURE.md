# Converzia Project - Three Major Work Sections

## 1. AI Content Generation & Personalization Engine

This section handles the intelligent generation of personalized job application emails. It scrapes company websites to extract business information, technology stack hints, and key services. Using Groq AI (llama-3.1-8b-instant model), it analyzes company pain points and generates email content based on three psychological formulas (PC, PEC, PPC) and seven different tones (Professional, Humorous, To the Point, etc.). The system creates enhanced subject lines, professional salutations, and personalized email bodies that reference specific company details, Abhishek's achievements, and relevant technical skills. It also generates follow-up emails by analyzing previous email context and engagement data from tracking CSVs.

**Key Functions:** `scrape_website_info()`, `analyze_company_pain_points()`, `get_email_formula_prompt()`, `generate_email()`, `generate_followup_email()`, `generate_enhanced_subject_line()`

---

## 2. Email Delivery & CRM Integration System

This section manages the delivery infrastructure and customer relationship management. It validates email addresses, filters out generic role-based emails (info@, support@), and sends emails through the Brevo API with optional PDF resume attachments. The system automatically syncs all contacts to HubSpot CRM, creating or updating contact records with company information, and adds email notes to contact timelines for tracking communication history. It handles error scenarios, tracks skipped emails, and implements rate limiting to prevent API abuse. Additionally, it processes email tracking data (opens, clicks) to determine follow-up strategies.

**Key Functions:** `is_valid_email_address()`, `is_role_based_email()`, `send_email()`, `upsert_hubspot_contact()`, `add_hubspot_note()`, `process_tracking_and_schedule_followups()`

---

## 3. User Interface & Workflow Orchestration

This section provides the Streamlit-based web interface that orchestrates the entire email automation workflow. It handles CSV file uploads for target companies with flexible encoding support (UTF-8, latin-1, cp1252), allows users to select email formulas and tones, upload resumes, and define batch processing ranges. The UI displays email previews before sending, shows real-time progress bars, manages error reporting for skipped emails, and provides quick access links to Brevo statistics and HubSpot CRM. It coordinates the sequential sending of emails with appropriate delays, handles follow-up email generation, and manages advanced tracking-based follow-up campaigns by processing engagement data from tracking CSVs.

**Key Functions:** Streamlit UI components (lines 852-1169), CSV processing, batch sending logic, progress tracking, error handling display

