"""
Utility functions for AI Resume Analyzer.
Handles file processing, text extraction, and data validation.
"""

import os
import re
from typing import List, Dict, Tuple, Optional
import PyPDF2
from docx import Document
from config import config


class FileProcessor:
    """Handle file upload and text extraction from various formats."""
    
    ALLOWED_EXTENSIONS = config.ALLOWED_EXTENSIONS
    
    @staticmethod
    def allowed_file(filename: str) -> bool:
        """Check if file extension is allowed."""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in FileProcessor.ALLOWED_EXTENSIONS
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting PDF text: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting DOCX text: {str(e)}")
    
    @staticmethod
    def extract_text_from_doc(file_path: str) -> str:
        """Extract text from DOC file (older format)."""
        try:
            # Try with python-docx first (works for some .doc files)
            return FileProcessor.extract_text_from_docx(file_path)
        except:
            raise Exception("DOC format requires docx library or conversion to DOCX")
    
    @staticmethod
    def extract_text_from_file(file_path: str) -> str:
        """Extract text based on file type."""
        if not os.path.exists(file_path):
            raise Exception("File not found")
        
        ext = file_path.rsplit('.', 1)[1].lower()
        
        if ext == 'pdf':
            return FileProcessor.extract_text_from_pdf(file_path)
        elif ext in ['docx', 'doc']:
            return FileProcessor.extract_text_from_docx(file_path)
        elif ext == 'txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read().strip()
        else:
            raise Exception(f"Unsupported file type: {ext}")


class TextProcessor:
    """Text processing and cleaning utilities."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s\-.,@]', '', text)
        return text.strip()
    
    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """Extract email address from text."""
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(pattern, text)
        return match.group(0) if match else None
    
    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """Extract phone number from text."""
        # Pattern for common phone formats
        pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        match = re.search(pattern, text)
        return match.group(0) if match else None
    
    @staticmethod
    def extract_skills_keywords(text: str) -> List[str]:
        """
        Extract potential skills from text.
        Looks for common technical and professional keywords.
        """
        # Common technical skills and keywords
        skill_keywords = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php',
            'ruby', 'go', 'rust', 'kotlin', 'swift', 'objective-c', 'scala',
            
            # Web Development
            'html', 'css', 'react', 'vue', 'angular', 'nodejs', 'node.js',
            'express', 'django', 'flask', 'fastapi', 'asp.net', 'spring',
            'webpack', 'babel', 'rest api', 'graphql', 'web development',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra',
            'sqlite', 'oracle', 'mariadb', 'dynamodb',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes',
            'jenkins', 'ci/cd', 'gitlab', 'github', 'bitbucket', 'terraform',
            'ansible', 'devops', 'cloud computing',
            
            # Data & AI
            'machine learning', 'deep learning', 'nlp', 'data science',
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy',
            'spark', 'hadoop', 'big data', 'analytics', 'statistics',
            'data analysis', 'ai', 'artificial intelligence',
            
            # Soft Skills
            'leadership', 'communication', 'teamwork', 'problem-solving',
            'project management', 'agile', 'scrum', 'kanban', 'analytical',
            'strategic thinking', 'time management', 'attention to detail',
            
            # Tools & Platforms
            'git', 'jira', 'slack', 'confluence', 'figma', 'adobe',
            'office', 'excel', 'powerpoint', 'salesforce', 'sap'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))  # Remove duplicates
    
    @staticmethod
    def extract_sections(text: str) -> Dict[str, str]:
        """Extract common resume sections."""
        sections = {
            'education': '',
            'experience': '',
            'skills': '',
            'projects': '',
            'certifications': '',
            'summary': ''
        }
        
        # Common section headers
        patterns = {
            'education': r'(?:education|academic|academic background|qualification)(.*?)(?=(?:experience|work|skills|project|certification|summary)|$)',
            'experience': r'(?:experience|work experience|employment|professional)(.*?)(?=(?:education|skills|project|certification|summary)|$)',
            'skills': r'(?:skills|technical skills|core competencies|technical expertise)(.*?)(?=(?:education|experience|project|certification|summary)|$)',
            'projects': r'(?:projects|portfolio|case studies)(.*?)(?=(?:education|experience|skills|certification|summary)|$)',
            'certifications': r'(?:certifications?|licenses|awards)(.*?)(?=(?:education|experience|skills|project|summary)|$)',
            'summary': r'(?:summary|objective|profile|about)(.*?)(?=(?:education|experience|skills|project|certification)|$)'
        }
        
        text_lower = text.lower()
        
        for section, pattern in patterns.items():
            match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
            if match:
                sections[section] = match.group(1).strip()
        
        return sections


class DataValidator:
    """Validate and sanitize input data."""
    
    @staticmethod
    def validate_resume_text(text: str) -> Tuple[bool, str]:
        """Validate that resume text is valid and has minimum content."""
        if not text or not text.strip():
            return False, "Resume text is empty"
        
        if len(text.strip()) < 100:
            return False, "Resume text is too short (minimum 100 characters)"
        
        if len(text) > 1000000:  # 1MB limit
            return False, "Resume text is too long (maximum 1MB)"
        
        return True, "Valid"
    
    @staticmethod
    def validate_job_description(text: str) -> Tuple[bool, str]:
        """Validate job description."""
        if not text or not text.strip():
            return False, "Job description is empty"
        
        if len(text.strip()) < 50:
            return False, "Job description is too short (minimum 50 characters)"
        
        if len(text) > 500000:  # 500KB limit
            return False, "Job description is too long (maximum 500KB)"
        
        return True, "Valid"
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Remove potentially dangerous characters from filename."""
        # Keep only alphanumeric, dots, hyphens, and underscores
        filename = re.sub(r'[^\w\s.-]', '', filename)
        # Remove leading/trailing whitespace
        filename = filename.strip()
        # Ensure it's not empty
        return filename or 'upload'


class ResumeParser:
    """Parse and extract structured data from resume text."""
    
    @staticmethod
    def parse_resume(text: str) -> Dict:
        """
        Parse resume and extract structured information.
        
        Returns:
            Dictionary with extracted: name, email, phone, education,
            skills, experience, projects, certifications
        """
        sections = TextProcessor.extract_sections(text)
        
        resume_data = {
            'name': ResumeParser._extract_name(text),
            'email': TextProcessor.extract_email(text),
            'phone': TextProcessor.extract_phone(text),
            'education': ResumeParser._extract_education(sections['education']),
            'skills': TextProcessor.extract_skills_keywords(text),
            'experience': ResumeParser._extract_experience(sections['experience']),
            'projects': ResumeParser._extract_projects(sections['projects']),
            'certifications': ResumeParser._extract_certifications(sections['certifications']),
            'summary': sections['summary'][:200] if sections['summary'] else ''  # First 200 chars
        }
        
        return resume_data
    
    @staticmethod
    def _extract_name(text: str) -> str:
        """Extract name (usually first line or before email)."""
        lines = text.split('\n')
        # First non-empty line is often the name
        for line in lines:
            line = line.strip()
            if line and len(line) < 100:
                # Heuristic: names don't contain email or phone
                if '@' not in line and '(' not in line:
                    return line
        return "Unknown"
    
    @staticmethod
    def _extract_education(text: str) -> List[Dict]:
        """Extract education information."""
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(?:bachelor|b\.?s\.?|b\.?a\.?)',
            r'(?:master|m\.?s\.?|m\.?a\.?)',
            r'(?:phd|ph\.?d\.?)',
            r'(?:diploma|associate)',
        ]
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 10:
                for pattern in degree_patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        education.append({'text': line})
                        break
        
        return education[:5]  # Return max 5 education entries
    
    @staticmethod
    def _extract_experience(text: str) -> List[Dict]:
        """Extract work experience information."""
        experience = []
        
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        # Group related lines as job entries
        for i, line in enumerate(lines[:10]):  # Limit to first 10 lines
            if len(line) > 10:
                experience.append({'text': line})
        
        return experience
    
    @staticmethod
    def _extract_projects(text: str) -> List[Dict]:
        """Extract project information."""
        projects = []
        
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        for line in lines[:5]:  # Max 5 projects
            if len(line) > 10:
                projects.append({'text': line})
        
        return projects
    
    @staticmethod
    def _extract_certifications(text: str) -> List[str]:
        """Extract certifications."""
        certifications = []
        
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        for line in lines[:5]:  # Max 5 certifications
            if len(line) > 5:
                certifications.append(line)
        
        return certifications
