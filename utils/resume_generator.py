from openai import OpenAI
import json
import os
import re

# GitHub Models endpoint
GITHUB_MODELS_ENDPOINT = "https://models.inference.ai.azure.com"


def get_ai_client():
    """Get configured OpenAI client for GitHub Models"""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise Exception("GITHUB_TOKEN not found in environment variables")

    return OpenAI(
        base_url=GITHUB_MODELS_ENDPOINT,
        api_key=token
    )


def clean_json_response(response_text):
    """
    Extract clean JSON from AI response, handling markdown code blocks.

    AI models sometimes wrap JSON in ```json ... ``` blocks which breaks parsing.
    """
    text = response_text.strip()

    # Remove markdown code blocks if present
    if text.startswith('```'):
        # Find the opening ``` and remove first line
        lines = text.split('\n')
        # Remove first line (```json or ```)
        lines = lines[1:]
        # Remove last line if it's closing ```
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        text = '\n'.join(lines)

    # Also handle case where ``` appears in the middle
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)

    return text.strip()


def generate_resume(old_resume, job_description, feedback=None):
    """
    Generate an optimized resume using GitHub Models based on job description.

    Args:
        old_resume: Original resume text
        job_description: Target job description
        feedback: Optional user feedback for regeneration/refinement

    Returns:
        Dictionary with structured resume data
    """

    # Build feedback section if provided
    feedback_section = ""
    if feedback and feedback.strip():
        feedback_section = f"""
IMPORTANT - User Feedback for Improvement:
{feedback}

Please incorporate this feedback while regenerating the resume.
"""

    prompt = f"""You are an expert ATS-optimized resume writer and career coach. Your goal is to create a resume that passes Applicant Tracking Systems and impresses hiring managers.

OPTIMIZATION GUIDELINES:
1. **ONE PAGE ONLY**: Keep the resume concise to fit on a SINGLE PAGE. Limit to 3-4 most relevant experiences, 2-3 bullet points each. Be selective and impactful.
2. **ATS Keywords**: Extract EXACT keywords and phrases from the job description. Use them naturally throughout the resume.
3. **Impact Metrics**: Quantify achievements with numbers, percentages, dollar amounts (e.g., "Increased sales by 45%", "Managed $2M budget")
4. **Action Verbs**: Start EVERY bullet point with a strong action verb (Led, Developed, Implemented, Optimized, Achieved, Spearheaded, etc.)
5. **Relevance First**: Prioritize and expand experience that directly matches job requirements
6. **Accuracy**: NEVER fabricate experience - only enhance and better articulate existing achievements
7. **Concise Language**: Remove filler words, be direct and impactful. Keep summary to 2-3 sentences max.
{feedback_section}
ORIGINAL RESUME:
{old_resume}

TARGET JOB DESCRIPTION:
{job_description}

Create an optimized, ATS-friendly resume. Return ONLY valid JSON (no markdown, no code blocks, no extra text):
{{
    "name": "Full Name",
    "contact": {{
        "email": "email@example.com",
        "phone": "phone number",
        "location": "City, State/Country",
        "linkedin": "LinkedIn URL or null if not available",
        "portfolio": "Portfolio/Website URL or null if not available"
    }},
    "summary": "Powerful 2-3 sentence professional summary with key qualifications matching the job. Include years of experience and top relevant skills.",
    "experience": [
        {{
            "title": "Job Title",
            "company": "Company Name",
            "location": "City, State",
            "dates": "Month Year - Month Year (or Present)",
            "achievements": [
                "Action verb + specific achievement + quantifiable result",
                "Action verb + responsibility + measurable impact",
                "Action verb + project/initiative + outcome"
            ]
        }}
    ],
    "education": [
        {{
            "degree": "Degree Name (e.g., Bachelor of Science in Computer Science)",
            "institution": "University/College Name",
            "location": "City, State",
            "graduation": "Month Year",
            "details": "GPA (if 3.5+), Honors, Relevant coursework, or null"
        }}
    ],
    "skills": {{
        "technical": ["Skill matching job requirements", "Another relevant skill"],
        "soft": ["Leadership", "Communication", "Problem-solving"]
    }},
    "certifications": [
        "Relevant Certification Name (Year)"
    ],
    "projects": [
        {{
            "name": "Project Name",
            "description": "Brief description highlighting relevance to target job",
            "technologies": ["Tech 1", "Tech 2"]
        }}
    ]
}}"""

    try:
        client = get_ai_client()
        model = os.getenv("AI_MODEL", "gpt-4o-mini")

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert ATS resume writer. Return ONLY valid JSON. No markdown code blocks, no explanations, just the JSON object."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=3000  # Increased for longer resumes
        )

        # Extract and clean the response
        raw_response = response.choices[0].message.content
        resume_json = clean_json_response(raw_response)

        # Parse JSON
        resume_data = json.loads(resume_json)

        return resume_data

    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"Error generating resume: {str(e)}")
