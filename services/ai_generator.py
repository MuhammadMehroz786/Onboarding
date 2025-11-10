import os
import logging
from openai import OpenAI

logger = logging.getLogger('onboarding_system')


class AIGenerator:
    """Service for generating AI-powered onboarding documents"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.agency_name = os.getenv('AGENCY_NAME', 'Our Agency')

    def _generate_content(self, prompt, max_tokens=2000):
        """Generate content using OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional HR specialist creating onboarding materials for a marketing agency."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )

            content = response.choices[0].message.content
            logger.info("AI content generated successfully")
            return content

        except Exception as e:
            logger.error(f"Error generating AI content: {e}")
            raise

    def generate_welcome_letter(self, employee_name, role, department, manager_name):
        """Generate personalized welcome letter"""
        prompt = f"""
Write a warm, professional welcome letter for a new employee at {self.agency_name}.

Employee details:
- Name: {employee_name}
- Role: {role}
- Department: {department}
- Manager: {manager_name}

The letter should:
- Welcome them to the team
- Express excitement about their role
- Briefly mention what makes our agency special
- Encourage them to ask questions and get involved
- Set a positive, supportive tone

Keep it to 2-3 paragraphs, professional but friendly.
"""
        return self._generate_content(prompt, max_tokens=800)

    def generate_90day_roadmap(self, employee_name, role, department):
        """Generate 90-day onboarding roadmap"""
        prompt = f"""
Create a detailed 90-day onboarding roadmap for a new {role} at {self.agency_name}.

Break it down into:
- Days 1-30: Learning & Foundation
- Days 31-60: Application & Growth
- Days 61-90: Independence & Impact

For each phase, include:
- Key objectives
- Specific tasks and milestones
- Skills to develop
- Success metrics

Make it specific to the {role} role in the {department} department.
Format with clear headings and bullet points.
"""
        return self._generate_content(prompt, max_tokens=2000)

    def generate_role_sops(self, role, department):
        """Generate standard operating procedures for the role"""
        prompt = f"""
Create a comprehensive Standard Operating Procedures (SOPs) guide for a {role} at {self.agency_name}.

Include:
1. Daily/Weekly Responsibilities
2. Tools & Software Used
3. Communication Protocols
4. Quality Standards
5. Common Workflows
6. Best Practices
7. Resources & References

Make it practical, actionable, and specific to a {role} in the {department} department.
Use clear headings and bullet points.
"""
        return self._generate_content(prompt, max_tokens=2000)

    def generate_culture_guide(self, employee_name):
        """Generate company culture and values guide"""
        prompt = f"""
Create a company culture guide for {self.agency_name} that welcomes {employee_name} to the team.

Include:
- Our core values
- What makes our agency unique
- How we work together
- Communication style
- Work-life balance approach
- How we celebrate wins
- How we handle challenges
- Ways to get involved and contribute

Make it inspiring, authentic, and actionable.
Keep it to 4-5 sections with clear headings.
"""
        return self._generate_content(prompt, max_tokens=1500)

    def generate_onboarding_docs(self, employee_name, role, department, manager_name):
        """
        Generate complete set of onboarding documents
        Returns list of documents ready to upload to Google Drive
        """
        try:
            documents = []

            logger.info(f"Generating onboarding documents for {employee_name}...")

            # Welcome letter
            welcome_content = self.generate_welcome_letter(employee_name, role, department, manager_name)
            documents.append({
                'name': 'Welcome_Letter.txt',
                'content': welcome_content,
                'mime_type': 'text/plain',
                'subfolder': '01 - Training & Onboarding'
            })

            # 90-day roadmap
            roadmap_content = self.generate_90day_roadmap(employee_name, role, department)
            documents.append({
                'name': 'Your_First_90_Days.txt',
                'content': roadmap_content,
                'mime_type': 'text/plain',
                'subfolder': '01 - Training & Onboarding'
            })

            # Role SOPs
            sop_content = self.generate_role_sops(role, department)
            documents.append({
                'name': f'{role.replace("_", " ").title()}_SOPs.txt',
                'content': sop_content,
                'mime_type': 'text/plain',
                'subfolder': '02 - Department Resources'
            })

            # Culture guide
            culture_content = self.generate_culture_guide(employee_name)
            documents.append({
                'name': 'Company_Culture_Guide.txt',
                'content': culture_content,
                'mime_type': 'text/plain',
                'subfolder': '01 - Training & Onboarding'
            })

            logger.info(f"Generated {len(documents)} onboarding documents")
            return documents

        except Exception as e:
            logger.error(f"Error generating onboarding docs: {e}", exc_info=True)
            # Return empty list instead of raising to allow onboarding to continue
            return []
