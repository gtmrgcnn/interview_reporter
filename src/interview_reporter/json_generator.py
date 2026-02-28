"""Generate candidate JSON from interview transcript using Ollama."""

import os
import json
import re
from pathlib import Path
from typing import Optional, Dict, Any, List
from .utils.ollama_client import OllamaClient
from .speaker_diarization import SpeakerDiarization


class CandidateJSONGenerator:
    """Generate structured candidate profile JSON from interview data."""

    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        """
        Initialize JSON generator.
        
        Args:
            ollama_client: OllamaClient instance
        """
        self.ollama_client = ollama_client or OllamaClient()
        self.diarizer = SpeakerDiarization(ollama_client)

    def load_resume_text(self, resume_path: str) -> str:
        """
        Load resume text from file.
        
        Args:
            resume_path: Path to resume file (txt, pdf, or docx)
            
        Returns:
            Resume text
        """
        if not os.path.exists(resume_path):
            return ""
        
        if resume_path.endswith('.txt'):
            with open(resume_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        
        elif resume_path.endswith('.pdf'):
            try:
                from pdfminer.high_level import extract_text
                return extract_text(resume_path)
            except:
                return ""
        
        elif resume_path.endswith('.docx'):
            try:
                from docx import Document
                doc = Document(resume_path)
                return "\n".join([p.text for p in doc.paragraphs])
            except:
                return ""
        
        return ""

    def load_jd_text(self, jd_path: str) -> str:
        """
        Load job description text.
        
        Args:
            jd_path: Path to job description file
            
        Returns:
            JD text
        """
        if os.path.exists(jd_path):
            with open(jd_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        return ""

    def extract_experience(self, transcript: str, resume: str) -> str:
        """Extract total years of experience."""
        combined = f"{transcript} {resume}".lower()
        
        # Look for patterns like "3 years", "3-5 years", "X.Y years"
        patterns = [
            r'(\d+)[\.\-]?(\d+)?\s*years?',
            r'(\d+)\s*year[s]?\.?$',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, combined)
            if match:
                return match.group(0)
        
        return "Unknown"

    def extract_projects_from_resume(self, resume: str) -> List[str]:
        """
        Extract project information from resume.
        
        Args:
            resume: Resume text
            
        Returns:
            List of project descriptions
        """
        projects = []
        
        if not resume:
            return projects
        
        # Look for project sections
        resume_lower = resume.lower()
        
        # Common project section markers
        project_markers = [
            'projects:', 'project experience:', 'key projects:', 
            'notable projects:', 'professional projects:'
        ]
        
        # Check if resume has a projects section
        has_project_section = any(marker in resume_lower for marker in project_markers)
        
        if has_project_section:
            lines = resume.split('\n')
            in_project_section = False
            current_project = []
            
            for line in lines:
                line_lower = line.lower().strip()
                
                # Start of project section
                if any(marker in line_lower for marker in project_markers):
                    in_project_section = True
                    continue
                
                # End of project section (new section starts)
                if in_project_section and line_lower and line.strip() and line.strip()[0].isupper():
                    if any(keyword in line_lower for keyword in ['skill', 'education', 'certification', 'experience:', 'summary']):
                        if current_project:
                            projects.append(' '.join(current_project))
                        break
                
                # Collect project lines
                if in_project_section and line.strip():
                    # Check if it's a bullet point or project description
                    if line.strip().startswith(('-', '•', '*', '○', '◦')) or any(c.isalnum() for c in line):
                        current_project.append(line.strip().lstrip('-•*○◦ '))
                    
                    # If we have accumulated text and hit a blank line, save project
                    if len(current_project) > 3:
                        projects.append(' '.join(current_project))
                        current_project = []
            
            # Add last project if exists
            if current_project:
                projects.append(' '.join(current_project))
        
        # Filter out very short entries
        projects = [p for p in projects if len(p) > 20]
        
        return projects[:5]  # Limit to 5 projects

    def extract_company_from_resume(self, resume: str) -> str:
        """
        Extract current/recent company name from resume.
        
        Args:
            resume: Resume text
            
        Returns:
            Company name or empty string
        """
        if not resume:
            return ""
        
        lines = resume.split('\n')
        
        # Look for company patterns
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Common company indicators
            if any(keyword in line_lower for keyword in ['currently working', 'presently', 'present']):
                # Look at previous line for company name
                if i > 0:
                    prev_line = lines[i-1].strip()
                    if prev_line and len(prev_line) < 100:
                        return prev_line
            
            # Look for company name patterns
            if 'company:' in line_lower or 'organization:' in line_lower:
                company = line.split(':', 1)[1].strip()
                return company
        
        return ""

    def extract_professional_experience_from_resume(self, resume: str) -> List[str]:
        """
        Extract professional experience descriptions from resume.
        
        Args:
            resume: Resume text
            
        Returns:
            List of experience bullet points
        """
        experience_points = []
        
        if not resume:
            return experience_points
        
        resume_lower = resume.lower()
        
        # Common experience section markers
        exp_markers = [
            'professional experience:', 'work experience:', 'experience:',
            'professional summary:', 'career summary:'
        ]
        
        # Check if resume has experience section
        has_exp_section = any(marker in resume_lower for marker in exp_markers)
        
        if has_exp_section:
            lines = resume.split('\n')
            in_exp_section = False
            
            for line in lines:
                line_lower = line.lower().strip()
                
                # Start of experience section
                if any(marker in line_lower for marker in exp_markers):
                    in_exp_section = True
                    continue
                
                # End of experience section
                if in_exp_section and line_lower:
                    if any(keyword in line_lower for keyword in ['technical skills:', 'education:', 'projects:', 'certifications:']):
                        break
                
                # Collect experience bullet points
                if in_exp_section and line.strip():
                    if line.strip().startswith(('-', '•', '*', '○', '◦')):
                        exp_point = line.strip().lstrip('-•*○◦ ')
                        if len(exp_point) > 20:
                            experience_points.append(exp_point)
        
        return experience_points[:10]  # Limit to 10 points

    def extract_coding_problems_from_interview(self, qa_pairs: List[Dict], transcript: str) -> List[str]:
        """
        Extract coding problems solved during interview.
        
        Args:
            qa_pairs: Q&A pairs from interview
            transcript: Full interview transcript
            
        Returns:
            List of coding problems
        """
        coding_problems = []
        transcript_lower = transcript.lower()
        
        # Keywords indicating coding problem
        coding_keywords = ['code', 'coding', 'program', 'write', 'implement', 'algorithm', 
                          'function', 'method', 'solution', 'solve', 'problem statement']
        
        for qa in qa_pairs:
            question = qa.get('question', '').lower()
            answer = qa.get('answer', '')
            
            # Check if question contains coding keywords
            if any(keyword in question for keyword in coding_keywords):
                # Extract problem description
                problem_desc = qa.get('question', '')[:200]
                
                # Try to get a concise description
                if 'write' in question or 'implement' in question:
                    coding_problems.append(problem_desc)
                elif 'code' in question or 'coding' in question:
                    coding_problems.append(problem_desc)
        
        # If no specific coding Q&A, check transcript for coding sessions
        if not coding_problems:
            # Look for common coding problem patterns
            if 'coding problem' in transcript_lower or 'coding question' in transcript_lower:
                coding_problems.append("Coding problem discussed during interview")
        
        return coding_problems[:3]  # Limit to 3 coding problems

    def extract_discussion_topics_from_interview(self, qa_pairs: List[Dict], transcript: str, 
                                                 job_description: str) -> List[str]:
        """
        Extract main discussion topics from interview.
        
        Args:
            qa_pairs: Q&A pairs from interview
            transcript: Full interview transcript
            job_description: Job description for context
            
        Returns:
            List of discussion topics
        """
        topics = []
        transcript_lower = transcript.lower()
        
        # Technical topics to look for based on JD and transcript
        technical_areas = {
            'Java Programming': ['java', 'jdk', 'jvm', 'collections', 'streams', 'lambda'],
            'Spring Framework': ['spring', 'spring boot', 'spring data', 'spring cloud'],
            'Microservices': ['microservice', 'microservices', 'service architecture'],
            'Database': ['database', 'sql', 'postgresql', 'mysql', 'query', 'indexing'],
            'REST APIs': ['rest', 'api', 'endpoint', 'restful'],
            'Cloud Platforms': ['aws', 'azure', 'cloud', 'deployment'],
            'Messaging': ['kafka', 'message queue', 'rabbitmq', 'messaging'],
            'Design Patterns': ['design pattern', 'singleton', 'factory', 'builder pattern'],
            'Concurrency': ['thread', 'concurrent', 'multithreading', 'synchronization'],
            'Docker/Kubernetes': ['docker', 'kubernetes', 'container', 'k8s'],
            'Testing': ['junit', 'test', 'unit test', 'integration test'],
            'Version Control': ['git', 'github', 'version control', 'repository'],
            'System Design': ['system design', 'architecture', 'scalability', 'performance']
        }
        
        # Check which topics were discussed
        for topic, keywords in technical_areas.items():
            if any(keyword in transcript_lower for keyword in keywords):
                topics.append(topic)
        
        # Extract specific questions/topics from Q&A
        for qa in qa_pairs:
            question = qa.get('question', '').strip()
            if question and len(question) > 20 and len(question) < 150:
                # Check if it's a good topic (not too generic)
                question_lower = question.lower()
                if not any(generic in question_lower for generic in ['tell me', 'introduce yourself', 'about you']):
                    # This is a specific technical question, use it as topic
                    if len(topics) < 8:  # Don't add too many
                        topics.append(f"{question[:80]}..." if len(question) > 80 else question)
        
        return topics[:10]  # Limit to top 10 topics

    def generate_json_via_llm(self, candidate_name: str, transcript: str, 
                             resume: str, job_description: str) -> Optional[Dict[str, Any]]:
        """
        Generate candidate JSON using Ollama LLM.
        
        Args:
            candidate_name: Candidate name
            transcript: Interview transcript
            resume: Resume text
            job_description: Job description
            
        Returns:
            Candidate JSON dictionary
        """
        # Check connection
        if not self.ollama_client.check_connection():
            print("Warning: Ollama not available. Using fallback generation.")
            return self.generate_json_fallback(candidate_name, transcript, resume, job_description)

        # Diarize transcript first
        segments = self.diarizer.diarize(transcript, method="pattern")  # Use fast method
        qa_pairs = self.diarizer.extract_q_and_a(segments)
        
        # Prepare questions and answers summary
        qa_text = "\n".join([f"Q: {qa['question'][:200]}\nA: {qa['answer'][:300]}" 
                            for qa in qa_pairs[:10]])  # First 10 Q&A pairs

        prompt = f"""Analyze an interview transcript, resume, and job description to create a structured candidate profile.

CANDIDATE NAME: {candidate_name}

TRANSCRIPT EXCERPT (Key Q&A):
{qa_text[:2000]}

RESUME EXCERPT:
{resume[:1000]}

JOB DESCRIPTION (Requirements):
{job_description[:1000]}

Generate a JSON response ONLY with this exact structure (no markdown, just JSON):
{{
  "name": "Candidate Name",
  "position": "Position Applied",
  "experience": "X years",
  "summary": "Professional summary (2-3 sentences) based on interview performance and background",
  "personal_info": ["Info 1", "Info 2", "Info 3"],
  "skills": [
    "Skill Name: Assessment and evidence from interview",
    "Another Skill: Detail from response"
  ],
  "recommendation": "Recommendation based on interview quality and fit",
  "company": "Current/Previous Company if mentioned",
  "projects": ["Project 1", "Project 2"]
}}"""

        try:
            response_text = self.ollama_client.generate(prompt)
            
            # Extract JSON from response
            import json
            # Try to find JSON block
            match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if match:
                json_str = match.group(0)
                candidate_data = json.loads(json_str)
                return candidate_data
        except Exception as e:
            print(f"Error in LLM generation: {e}")
        
        return None

    def generate_json_fallback(self, candidate_name: str, transcript: str, 
                              resume: str, job_description: str) -> Dict[str, Any]:
        """
        Generate candidate JSON using intelligent parsing (fallback).
        
        Args:
            candidate_name: Candidate name
            transcript: Interview transcript
            resume: Resume text
            job_description: Job description
            
        Returns:
            Candidate JSON dictionary
        """
        combined = f"{transcript} {resume}".lower()
        
        # Extract experience
        experience = self.extract_experience(transcript, resume)
        
        # Extract position from JD or default
        position = "Backend Developer"
        if "java backend" in job_description.lower():
            position = "Java Backend Developer"
        elif "frontend" in job_description.lower():
            position = "Frontend Developer"
        elif "fullstack" in job_description.lower():
            position = "Full Stack Developer"
        
        # Diarize to get Q&A
        segments = self.diarizer.diarize(transcript, method="pattern")
        qa_pairs = self.diarizer.extract_q_and_a(segments)
        
        # Enhanced skill extraction - try LLM first, fallback to pattern matching
        print(f"  🤖 Analyzing skills with LLM...")
        skills_found = self._extract_skills_with_llm(transcript, resume, job_description)
        if not skills_found or len(skills_found) < 2:
            print(f"  📋 Using pattern-based skill extraction (LLM fallback)...")
            skills_found = self._extract_skills_with_evidence(transcript, qa_pairs)
        
        if not skills_found:
            skills_found = [
                f"{position} skills: Discussed in interview",
                "Software Development: Professional experience"
            ]
        
        summary = f"{candidate_name} is a {position} professional with {experience} of experience. "
        if qa_pairs:
            summary += f"Demonstrated strong knowledge in system design, microservices architecture, and backend technologies. Shows good problem-solving skills and understanding of software best practices."
        else:
            summary += f"Applying for the {position} role."
        
        # Extract recommendation - try LLM first, fallback to pattern matching
        print(f"  🤖 Generating recommendation with LLM...")
        recommendation = self._generate_recommendation_with_llm(transcript, resume, job_description)
        if not recommendation or recommendation.startswith("Selected - Candidate demonstrates"):
            print(f"  📋 Using pattern-based recommendation (LLM fallback)...")
            recommendation = self._generate_recommendation(qa_pairs, job_description, transcript)
        
        # Extract company and projects from resume
        company = self.extract_company_from_resume(resume)
        projects_from_resume = self.extract_projects_from_resume(resume)
        professional_experience = self.extract_professional_experience_from_resume(resume)
        
        # Build candidate data
        candidate_data = {
            "name": candidate_name,
            "position": position,
            "experience": experience,
            "summary": summary,
            "personal_info": [
                f"Name: {candidate_name}",
                f"Position Applied: {position}",
                f"Total Experience: {experience}",
            ],
            "skills": skills_found,
            "recommendation": recommendation,
            "company": company,
        }
        
        # Add professional experience if found in resume
        if professional_experience:
            candidate_data["professional_experience"] = professional_experience
        
        # Add projects if found in resume
        if projects_from_resume:
            candidate_data["projects"] = projects_from_resume
        
        # Add Q&A from interview separately (not as projects)
        if qa_pairs:
            candidate_data["interview_qa"] = qa_pairs[:3]
            
            # Extract interview highlights (coding problems and discussion topics)
            print(f"  🗣️  Extracting interview highlights...")
            coding_problems = self.extract_coding_problems_from_interview(qa_pairs, transcript)
            discussion_topics = self.extract_discussion_topics_from_interview(qa_pairs, transcript, job_description)
            
            # Add interview highlights if any found
            interview_highlights = {}
            if coding_problems:
                interview_highlights["coding_problems"] = coding_problems
            if discussion_topics:
                interview_highlights["discussion_topics"] = discussion_topics
            
            if interview_highlights:
                candidate_data["interview_highlights"] = interview_highlights
        
        return candidate_data

    def _extract_skills_with_llm(self, transcript: str, resume: str, job_description: str) -> List[str]:
        """
        Use LLM to intelligently extract skills with evidence from interview.
        
        Args:
            transcript: Interview transcript
            resume: Resume text
            job_description: Job description
            
        Returns:
            List of skills with evidence
        """
        try:
            prompt = f"""Analyze this interview transcript and extract ONLY the demonstrated technical skills.
For each skill, provide specific evidence from the interview showing the candidate's knowledge level.

Format your response as a JSON array of objects like:
{{"skill": "Java Programming", "evidence": "Discussed streams API and collection handling in detail"}}

Include only skills that were:
1. Actually demonstrated in the interview (not just mentioned)
2. Relevant to the job description
3. Backed by specific examples or discussions

Interview Transcript:
{transcript[:3000]}

Job Description:
{job_description[:1000]}

Provide 5-8 most important skills with strong evidence. Format as valid JSON array only, no other text."""

            response = self.ollama_client.generate(prompt, stream=False)
            
            try:
                # Try to parse JSON from response
                json_match = re.search(r'\[.*\]', response, re.DOTALL)
                if json_match:
                    skills_data = json.loads(json_match.group(0))
                    skills = [f"{s['skill']}: {s['evidence']}" for s in skills_data if 'skill' in s and 'evidence' in s]
                    if skills:
                        return skills[:8]
            except:
                pass
        except:
            pass
        
        # Fallback to pattern matching if LLM fails
        return self._extract_skills_with_evidence(transcript, [])

    def _extract_skills_with_evidence(self, transcript: str, qa_pairs: List[Dict]) -> List[str]:
        """Extract skills with evidence from interview responses."""
        skills_evidence = {}
        
        # Skill patterns with evidence extraction
        skill_patterns = {
            "Java Programming": {
                "keywords": ["java", "stream", "comparator", "map", "entry set"],
                "evidence": "Demonstrated Java 8+ knowledge with streams API and collection handling"
            },
            "Spring Boot": {
                "keywords": ["spring boot", "spring framework"],
                "evidence": "Experience building microservices with Spring Boot framework"
            },
            "Microservices Architecture": {
                "keywords": ["microservices", "distributed", "service", "architecture"],
                "evidence": "Shows understanding of microservices patterns and deployment models"
            },
            "Kafka/Message Queues": {
                "keywords": ["kafka", "topic", "partition", "consumer", "offset"],
                "evidence": "Expert-level understanding of Kafka topics, partitions, consumer groups, and offset management"
            },
            "Database Design": {
                "keywords": ["sql", "query", "database", "indexing", "join", "postgresql", "mysql"],
                "evidence": "Knowledge of query optimization, indexing strategies, and database design principles"
            },
            "Design Patterns": {
                "keywords": ["builder pattern", "design pattern", "abstract", "interface"],
                "evidence": "Understanding of builder pattern and OOP principles (abstract vs interface)"
            },
            "REST API Development": {
                "keywords": ["rest", "api", "endpoint"],
                "evidence": "Experience designing and implementing REST APIs"
            },
        }
        
        transcript_lower = transcript.lower()
        
        for skill_name, skill_info in skill_patterns.items():
            keywords = skill_info["keywords"]
            found = False
            for keyword in keywords:
                if keyword in transcript_lower:
                    found = True
                    break
            
            if found:
                skills_evidence[skill_name] = skill_info["evidence"]
        
        # Format as list
        skills_list = [f"{skill}: {evidence}" 
                      for skill, evidence in skills_evidence.items()]
        
        return skills_list if skills_list else []

    def _generate_recommendation_with_llm(self, transcript: str, resume: str, job_description: str) -> str:
        """
        Use LLM to generate intelligent recommendation with reasoning.
        
        Args:
            transcript: Interview transcript
            resume: Resume text
            job_description: Job description
            
        Returns:
            Recommendation text
        """
        try:
            prompt = f"""Based on this interview, provide a hiring recommendation for a Java Backend Developer role.

Evaluate:
1. Technical depth and breadth
2. Communication and problem-solving ability
3. Relevant experience 
4. Fit with job requirements
5. Learning potential

Interview Excerpt:
{transcript[:2500]}

Provide ONE of: Highly Recommended | Recommended | Selected | Re-evaluate

Then briefly explain (2-3 strong reasons supporting your decision).
Format: [RATING]: [Reason 1], [Reason 2], [Reason 3]"""

            response = self.ollama_client.generate(prompt, stream=False)
            
            # Extract the rating and reasoning
            if "Highly Recommended" in response:
                lines = response.split('\n')
                for line in lines[:3]:
                    if "Highly Recommended" in line:
                        return line.strip() if line.strip() else "Highly Recommended - Demonstrates strong technical knowledge and excellent fit."
                return "Highly Recommended - Demonstrates strong technical knowledge and excellent fit."
            elif "Recommended" in response:
                lines = response.split('\n')
                for line in lines[:3]:
                    if "Recommended" in line and "Highly" not in line:
                        return line.strip() if line.strip() else "Recommended - Shows solid technical foundation and relevant experience."
                return "Recommended - Shows solid technical foundation and relevant experience."
            elif "Selected" in response:
                return "Selected - Candidate meets core requirements and demonstrates relevant technical skills."
            else:
                return "Selected - Candidate demonstrates relevant technical knowledge and good interview performance."
        except Exception:
            pass
        
        # Fallback to pattern-based
        return self._generate_recommendation([], job_description, transcript)

    def _generate_recommendation(self, qa_pairs: List[Dict], job_description: str, transcript: str) -> str:
        """Generate data-driven recommendation based on interview."""
        
        transcript_lower = transcript.lower()
        strengths = []
        
        # Analyze presence of key technical skills from JD
        jd_lower = job_description.lower()
        
        # Check for specific technical knowledge
        if "microservices" in transcript_lower:
            strengths.append("microservices architecture expertise")
        if "spring boot" in transcript_lower or "spring" in transcript_lower:
            strengths.append("Spring Boot proficiency")
        if "kafka" in transcript_lower:
            strengths.append("messaging systems (Kafka) knowledge")
        if "java" in transcript_lower and ("stream" in transcript_lower or "comparator" in transcript_lower):
            strengths.append("advanced Java programming skills")
        if "query" in transcript_lower or "optimization" in transcript_lower or "indexing" in transcript_lower:
            strengths.append("database optimization expertise")
        if "design pattern" in transcript_lower or "builder pattern" in transcript_lower:
            strengths.append("understanding of design patterns")
        if "api" in transcript_lower or "rest" in transcript_lower:
            strengths.append("REST API development experience")
        
        # Analyze response quality
        if qa_pairs:
            avg_response_length = sum(len(qa.get("answer", "").split()) 
                                     for qa in qa_pairs if qa.get("answer")) / len(qa_pairs)
        else:
            avg_response_length = len(transcript.split())  # Use full transcript length
        
        # Extract experience from transcript
        experiences = re.findall(r'(\d+\.?\d*)\s*years?', transcript_lower)
        if experiences:
            try:
                total_exp = float(experiences[0])
                if total_exp >= 5:
                    strengths.append("significant industry experience")
                elif total_exp >= 3:
                    strengths.append("solid professional experience")
            except:
                pass
        
        # Generate recommendation
        if not strengths:
            return "Selected - Candidate has relevant technical knowledge and interview responses were comprehensive."
        
        if avg_response_length > 50:
            if len(strengths) >= 4:
                rec = f"Highly Recommended - Demonstrated {', '.join(strengths)}. Strong technical depth and excellent communication skills."
            elif len(strengths) >= 2:
                rec = f"Recommended - Shows {', '.join(strengths)}. Candidate has strong technical foundation and good problem-solving approach."
            else:
                rec = f"Recommended - Demonstrated {strengths[0]}. Good technical knowledge shown in interview."
        elif avg_response_length > 30:
            rec = f"Selected - Has relevant experience with {', '.join(strengths) if strengths else 'required technologies'}. Proceed with next round of evaluation."
        else:
            rec = f"Selected - Candidate demonstrates knowledge of {', '.join(strengths) if strengths else 'backend development'} with practical experience."
        
        return rec

    def generate(self, candidate_name: str, transcript: str, resume_path: str, 
                jd_path: str, method: str = "llm") -> Dict[str, Any]:
        """
        Generate candidate JSON.
        
        Args:
            candidate_name: Candidate name
            transcript: Interview transcript
            resume_path: Path to resume file
            jd_path: Path to job description file
            method: Generation method ('llm' or 'fallback')
            
        Returns:
            Candidate JSON dictionary
        """
        resume = self.load_resume_text(resume_path)
        jd = self.load_jd_text(jd_path)
        
        if method == "llm":
            result = self.generate_json_via_llm(candidate_name, transcript, resume, jd)
            if result:
                return result
        
        # Use fallback if LLM fails or requested
        return self.generate_json_fallback(candidate_name, transcript, resume, jd)

    def save_json(self, candidate_data: Dict[str, Any], output_path: str):
        """
        Save candidate JSON to file.
        
        Args:
            candidate_data: Candidate dictionary
            output_path: Path to save JSON file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(candidate_data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Candidate JSON saved: {output_path}")

    def __repr__(self) -> str:
        return f"CandidateJSONGenerator(ollama_client={self.ollama_client})"
