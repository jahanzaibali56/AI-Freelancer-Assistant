import os
from flask import current_app
from groq import Groq, GroqError

from config import Config


def fallback_content(content_type, data):
    if content_type == "proposal":
        return f"""
Dear {data.get("client_name", "Client")},

Thank you for sharing the details of your project, "{data.get("project_title", "your project")}".

I understand that you need {data.get("project_description", "professional project support")}. With experience in {data.get("skills", "the required skills")}, I can help deliver a clean, reliable, and professional solution.

I can complete this project within {data.get("timeline", "the required timeline")} and work according to your expected budget of {data.get("budget", "the discussed budget")}.

Best regards,
Freelancer
"""

    if content_type == "cover_letter":
        return f"""
Dear Hiring Manager,

I am writing to apply for the {data.get("job_title", "position")} role at {data.get("company_name", "your company")}.

I have experience in {data.get("experience", "relevant projects")} and skills in {data.get("skills", "the required technologies")}.

Portfolio: {data.get("portfolio_url", "Available upon request")}

Best regards,
Applicant
"""

    if content_type == "gig_description":
        return f"""
Professional Gig Description

I will provide high-quality {data.get("service_category", "freelance")} services using {data.get("skills", "the required skills")}.

SEO Keywords:
{data.get("service_category", "freelance service")}, {data.get("skills", "professional freelancer")}

FAQ:
Q: What do you need to start?
A: Project details, requirements, and references.
"""

    if content_type == "pricing":
        price = data["suggested_price"]
        return f"""
Suggested Price: {price:.2f}

Recommended Delivery Time: Based on the estimated hours and urgency.

Market Analysis: Price is calculated from hourly rate, hours, complexity, urgency, charges, and tax.

Service Improvement Tips:
- Define deliverables clearly.
- Add revision limits.
- Use milestones.
"""

    if content_type == "client_reply":
        return """
Hello,

Thank you for your message. I understand your requirements and will review the details carefully.

Best regards,
Freelancer
"""

    if content_type == "contract":
        return f"""
FREELANCE SERVICE CONTRACT

Client Details:
{data.get("client_details", "Client information")}

Freelancer Details:
{data.get("freelancer_details", "Freelancer information")}

Project Scope:
{data.get("project_scope", "Project work and deliverables")}

Timeline:
{data.get("timeline", "Agreed timeline")}

Payment Terms:
{data.get("payment_terms", "Agreed payment terms")}

Terms and Conditions:
{data.get("terms_conditions", "Standard terms")}
"""

    return "AI service is currently unavailable. Please try again later."


def build_prompt(content_type, data):
    if content_type == "proposal":
        return f"""
Write a professional freelance proposal.

Client Name: {data.get("client_name")}
Project Title: {data.get("project_title")}
Project Description: {data.get("project_description")}
Skills: {data.get("skills")}
Budget: {data.get("budget")}
Timeline: {data.get("timeline")}
Tone: {data.get("tone")}
"""

    if content_type == "cover_letter":
        return f"""
Write a professional cover letter.

Job Title: {data.get("job_title")}
Company Name: {data.get("company_name")}
Experience: {data.get("experience")}
Skills: {data.get("skills")}
Portfolio URL: {data.get("portfolio_url")}
"""

    if content_type == "gig_description":
        return f"""
Create a Fiverr/Upwork style gig description.

Service Category: {data.get("service_category")}
Skills: {data.get("skills")}
Experience Level: {data.get("experience_level")}
Delivery Time: {data.get("delivery_time")}
Features: {data.get("features")}
Revisions: {data.get("revisions")}

Include description, SEO keywords, and FAQ suggestions.
"""

    if content_type == "pricing":
        return f"""
Analyze freelance project pricing.

Hourly Rate: {data.get("hourly_rate")}
Estimated Hours: {data.get("estimated_hours")}
Project Complexity: {data.get("project_complexity")}
Urgency: {data.get("urgency")}
Additional Charges: {data.get("additional_charges")}
Tax: {data.get("tax")}

Provide suggested price, delivery time, market analysis, and tips.
"""

    if content_type == "client_reply":
        return f"""
Write a professional client reply.

Client Message:
{data.get("client_message")}

Reply Tone: {data.get("reply_tone")}
"""

    if content_type == "contract":
        return f"""
Generate a professional freelance contract.

Client Details: {data.get("client_details")}
Freelancer Details: {data.get("freelancer_details")}
Project Scope: {data.get("project_scope")}
Timeline: {data.get("timeline")}
Payment Terms: {data.get("payment_terms")}
Terms and Conditions: {data.get("terms_conditions")}
"""

    return str(data)


def generate_ai_content(content_type, data):
    if not Config.GROQ_API_KEY:
        return fallback_content(content_type, data), "Fallback AI"

    prompt = build_prompt(content_type, data)
    try:
        with Groq(api_key=Config.GROQ_API_KEY, timeout=15, max_retries=0) as client:
            response = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL") or "llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional AI assistant for freelancers."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1200
            )

        content = response.choices[0].message.content
        if content:
            return content, "Groq"
    except GroqError as error:
        current_app.logger.warning("Groq generation failed (%s)", type(error).__name__)

    return fallback_content(content_type, data), "Fallback AI"
