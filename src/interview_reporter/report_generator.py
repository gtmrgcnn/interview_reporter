"""Generate PDF reports from candidate JSON using ReportLab."""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.lib.units import inch


class ReportGenerator:
    """Generate professional PDF reports from candidate JSON."""

    def __init__(self, template: str = "professional"):
        """
        Initialize report generator.
        
        Args:
            template: Report template ('professional' or 'detailed')
        """
        self.template = template
        self.styles = getSampleStyleSheet()
        self._init_custom_styles()

    def _init_custom_styles(self):
        """Initialize custom paragraph styles."""
        custom_styles = [
            ('Title', {
                'parent': self.styles['Heading1'],
                'fontSize': 24,
                'textColor': colors.HexColor('#1f4788'),
                'spaceAfter': 6,
                'alignment': TA_CENTER,
                'fontName': 'Helvetica-Bold'
            }),
            ('CandidateName', {
                'parent': self.styles['Heading2'],
                'fontSize': 16,
                'textColor': colors.HexColor('#2c5aa0'),
                'spaceAfter': 4,
                'alignment': TA_CENTER,
                'fontName': 'Helvetica-Bold'
            }),
            ('SectionHeading', {
                'parent': self.styles['Heading2'],
                'fontSize': 12,
                'textColor': colors.HexColor('#1f4788'),
                'spaceAfter': 8,
                'spaceBefore': 12,
                'fontName': 'Helvetica-Bold',
                'borderColor': colors.HexColor('#4a90e2'),
                'borderPadding': 6,
            }),
            ('BodyText', {
                'parent': self.styles['Normal'],
                'fontSize': 10,
                'alignment': TA_JUSTIFY,
                'spaceAfter': 6,
            }),
            ('Bullet', {
                'parent': self.styles['Normal'],
                'fontSize': 10,
                'leftIndent': 20,
                'bulletIndent': 10,
                'spaceAfter': 4,
            }),
        ]
        
        for name, params in custom_styles:
            try:
                # Only add if it doesn't already exist
                if name not in self.styles:
                    self.styles.add(ParagraphStyle(name=name, **params))
            except KeyError:
                # Style already exists, skip
                pass

    def load_candidate_json(self, json_path: str) -> Optional[Dict[str, Any]]:
        """
        Load candidate JSON file.
        
        Args:
            json_path: Path to candidate JSON file
            
        Returns:
            Candidate dictionary or None
        """
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading JSON: {e}")
            return None

    def _create_professional_report(self, doc, candidate: Dict[str, Any]) -> List:
        """Create professional format report content."""
        story = []
        
        # Title
        story.append(Paragraph("Interview Evaluation Report", self.styles['Title']))
        story.append(Spacer(1, 0.2 * inch))
        
        # Candidate info
        story.append(Paragraph(candidate.get("name", "Unknown"), self.styles['CandidateName']))
        position = candidate.get("position", "N/A")
        story.append(Paragraph(position, self.styles['Normal']))
        if candidate.get("company"):
            story.append(Paragraph(f"Company: {candidate.get('company')}", self.styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeading']))
        summary = candidate.get("summary", "No summary available")
        story.append(Paragraph(summary, self.styles['BodyText']))
        story.append(Spacer(1, 0.2 * inch))
        
        # Background
        story.append(Paragraph("Candidate Background", self.styles['SectionHeading']))
        experience = candidate.get("experience", "N/A")
        story.append(Paragraph(f"<b>Experience:</b> {experience}", self.styles['BodyText']))
        
        personal_info = candidate.get("personal_info", [])
        if personal_info:
            story.append(Paragraph("Personal Information:", self.styles['Normal']))
            for info in personal_info:
                story.append(Paragraph(f"• {info}", self.styles['Bullet']))
        story.append(Spacer(1, 0.2 * inch))
        
        # Technical Skills
        story.append(Paragraph("Technical Skills Assessment", self.styles['SectionHeading']))
        skills = candidate.get("skills", [])
        if skills:
            for skill in skills:
                story.append(Paragraph(f"• {skill}", self.styles['Bullet']))
        else:
            story.append(Paragraph("No skills documented", self.styles['BodyText']))
        story.append(Spacer(1, 0.2 * inch))
        
        # Professional Experience (from resume)
        professional_experience = candidate.get("professional_experience", [])
        if professional_experience:
            story.append(Paragraph("Professional Experience", self.styles['SectionHeading']))
            for exp in professional_experience:
                story.append(Paragraph(f"• {exp}", self.styles['Bullet']))
            story.append(Spacer(1, 0.2 * inch))
        
        # Projects (from resume)
        projects = candidate.get("projects", [])
        if projects:
            story.append(Paragraph("Projects", self.styles['SectionHeading']))
            for idx, project in enumerate(projects, 1):
                # Projects from resume are strings
                if isinstance(project, str):
                    story.append(Paragraph(f"<b>Project {idx}:</b> {project}", self.styles['Bullet']))
                    story.append(Spacer(1, 0.1 * inch))
                # Legacy support for dict format (shouldn't happen with new logic)
                elif isinstance(project, dict):
                    proj_desc = project.get("description", "") or project.get("name", "")
                    if proj_desc:
                        story.append(Paragraph(f"<b>Project {idx}:</b> {proj_desc}", self.styles['Bullet']))
                        story.append(Spacer(1, 0.1 * inch))
            story.append(Spacer(1, 0.2 * inch))
        
        # Interview Highlights (new format) or Interview Q&A (legacy format)
        interview_highlights = candidate.get("interview_highlights", {})
        interview_qa = candidate.get("interview_qa", [])
        
        if interview_highlights:
            # New format: Coding problems and discussion topics
            story.append(Paragraph("Interview Highlights", self.styles['SectionHeading']))
            
            # Coding Problems
            coding_problems = interview_highlights.get("coding_problems", [])
            if coding_problems:
                story.append(Paragraph("<b>Coding Problems Solved:</b>", self.styles['Normal']))
                for problem in coding_problems:
                    problem_display = problem[:200] + "..." if len(problem) > 200 else problem
                    story.append(Paragraph(f"• {problem_display}", self.styles['Bullet']))
                story.append(Spacer(1, 0.1 * inch))
            
            # Discussion Topics
            discussion_topics = interview_highlights.get("discussion_topics", [])
            if discussion_topics:
                story.append(Paragraph("<b>Discussed Topics:</b>", self.styles['Normal']))
                for idx, topic in enumerate(discussion_topics, 1):
                    topic_display = topic[:150] + "..." if len(topic) > 150 else topic
                    story.append(Paragraph(f"{idx}. {topic_display}", self.styles['Bullet']))
                story.append(Spacer(1, 0.1 * inch))
            
            story.append(Spacer(1, 0.2 * inch))
            
        elif interview_qa:
            # Legacy format: Q&A pairs (fallback)
            story.append(Paragraph("Interview Highlights", self.styles['SectionHeading']))
            for qa in interview_qa:
                if isinstance(qa, dict):
                    q = qa.get("question", "").strip()
                    a = qa.get("answer", "").strip()
                    if q and a:
                        # Truncate long responses for readability
                        q_display = q[:200] + "..." if len(q) > 200 else q
                        a_display = a[:300] + "..." if len(a) > 300 else a
                        story.append(Paragraph(f"<b>Q:</b> {q_display}", self.styles['Normal']))
                        story.append(Paragraph(f"<b>A:</b> {a_display}", self.styles['Bullet']))
                        story.append(Spacer(1, 0.1 * inch))
            story.append(Spacer(1, 0.2 * inch))
        
        # Recommendation
        story.append(Paragraph("Recommendation", self.styles['SectionHeading']))
        recommendation = candidate.get("recommendation", "Evaluation pending")
        story.append(Paragraph(recommendation, self.styles['BodyText']))
        story.append(Spacer(1, 0.3 * inch))
        
        # Footer
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph(
            "Report Prepared By: Interview Evaluation System | Confidential - Candidate Evaluation",
            ParagraphStyle('footer', parent=self.styles['Normal'], fontSize=8, 
                         textColor=colors.grey, alignment=TA_CENTER)
        ))
        
        return story

    def _create_detailed_report(self, doc, candidate: Dict[str, Any]) -> List:
        """Create detailed format report content."""
        story = []
        
        # Similar to professional but with more details
        story = self._create_professional_report(doc, candidate)
        
        return story

    def generate(self, candidate_json: Dict[str, Any], output_path: str) -> bool:
        """
        Generate PDF report from candidate JSON.
        
        Args:
            candidate_json: Candidate dictionary
            output_path: Path to save PDF
            
        Returns:
            True if successful
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=0.75 * inch,
                leftMargin=0.75 * inch,
                topMargin=0.75 * inch,
                bottomMargin=0.75 * inch
            )
            
            # Build content based on template
            if self.template == "detailed":
                story = self._create_detailed_report(doc, candidate_json)
            else:
                story = self._create_professional_report(doc, candidate_json)
            
            # Build PDF
            doc.build(story)
            print(f"✓ PDF report saved: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return False

    def generate_from_file(self, json_path: str, output_path: str) -> bool:
        """
        Generate PDF from candidate JSON file.
        
        Args:
            json_path: Path to candidate JSON file
            output_path: Path to save PDF
            
        Returns:
            True if successful
        """
        candidate = self.load_candidate_json(json_path)
        if not candidate:
            return False
        
        return self.generate(candidate, output_path)

    def batch_generate(self, json_directory: str, output_directory: str) -> int:
        """
        Generate PDFs for all candidate JSON files in directory.
        
        Args:
            json_directory: Directory containing candidate JSON files
            output_directory: Directory to save PDF reports
            
        Returns:
            Number of reports generated
        """
        os.makedirs(output_directory, exist_ok=True)
        count = 0
        
        json_files = Path(json_directory).glob("**/*_candidate.json")
        
        for json_file in json_files:
            candidate_name = json_file.parent.name
            output_filename = f"Interview_Report_{candidate_name}.pdf"
            output_path = os.path.join(output_directory, output_filename)
            
            if self.generate_from_file(str(json_file), output_path):
                count += 1
        
        print(f"\n✓ Generated {count} PDF reports")
        return count

    def __repr__(self) -> str:
        return f"ReportGenerator(template={self.template})"
