"""
AI Analysis module for resume and job description matching.
Uses NLP, keyword analysis, and AI API for intelligent recommendations.
"""

import re
from typing import List, Dict, Tuple, Optional
from collections import Counter
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords

# Optional Google Generative AI import
try:
    from google import genai
    GOOGLE_AI_AVAILABLE = True
except ImportError:
    GOOGLE_AI_AVAILABLE = False

from config import config

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class SkillMatcher:
    """Match skills between resume and job description."""
    
    # Comprehensive skill dictionary with synonyms
    SKILL_DATABASE = {
        # Programming Languages
        'python': ['python', 'py'],
        'java': ['java'],
        'javascript': ['javascript', 'js', 'node', 'nodejs', 'node.js'],
        'typescript': ['typescript', 'ts'],
        'csharp': ['c#', 'csharp', '.net'],
        'cpp': ['c++', 'cpp'],
        'php': ['php'],
        'ruby': ['ruby'],
        'go': ['go', 'golang'],
        'rust': ['rust'],
        'swift': ['swift'],
        'kotlin': ['kotlin'],
        
        # Web Development
        'react': ['react', 'react.js', 'reactjs'],
        'vue': ['vue', 'vue.js', 'vuejs'],
        'angular': ['angular', 'angularjs'],
        'html': ['html', 'html5'],
        'css': ['css', 'css3'],
        'flask': ['flask'],
        'django': ['django'],
        'fastapi': ['fastapi'],
        'express': ['express', 'expressjs'],
        'rest_api': ['rest', 'rest api', 'restful'],
        'graphql': ['graphql'],
        
        # Databases
        'sql': ['sql', 'tsql'],
        'mysql': ['mysql'],
        'postgresql': ['postgresql', 'postgres', 'psql'],
        'mongodb': ['mongodb', 'mongo', 'nosql'],
        'redis': ['redis'],
        'dynamodb': ['dynamodb'],
        'sqlite': ['sqlite'],
        'oracle': ['oracle'],
        
        # Cloud & DevOps
        'aws': ['aws', 'amazon web services'],
        'azure': ['azure', 'microsoft azure'],
        'gcp': ['gcp', 'google cloud', 'google cloud platform'],
        'docker': ['docker', 'containerization'],
        'kubernetes': ['kubernetes', 'k8s'],
        'jenkins': ['jenkins', 'ci/cd'],
        'git': ['git', 'github', 'gitlab', 'bitbucket'],
        'terraform': ['terraform'],
        'ansible': ['ansible'],
        
        # Data & AI
        'machine_learning': ['machine learning', 'ml'],
        'deep_learning': ['deep learning', 'neural networks'],
        'tensorflow': ['tensorflow'],
        'pytorch': ['pytorch'],
        'scikit_learn': ['scikit-learn', 'sklearn'],
        'pandas': ['pandas'],
        'numpy': ['numpy'],
        'data_science': ['data science', 'analytics'],
        'nlp': ['nlp', 'natural language processing'],
        'computer_vision': ['computer vision', 'cv'],
        
        # Soft Skills
        'leadership': ['leadership', 'leader', 'leading'],
        'communication': ['communication', 'communicating'],
        'teamwork': ['teamwork', 'team', 'collaboration', 'collaborative'],
        'problem_solving': ['problem-solving', 'problem solving', 'analytical'],
        'project_management': ['project management', 'pmp'],
        'agile': ['agile', 'scrum', 'kanban'],
    }
    
    @staticmethod
    def extract_skills_from_text(text: str) -> List[str]:
        """Extract skills from text using skill database."""
        text_lower = text.lower()
        found_skills = set()
        
        for skill, keywords in SkillMatcher.SKILL_DATABASE.items():
            for keyword in keywords:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, text_lower):
                    found_skills.add(skill)
        
        return sorted(list(found_skills))
    
    @staticmethod
    def match_skills(resume_text: str, job_text: str) -> Tuple[List[str], List[str]]:
        """
        Match skills between resume and job description.
        
        Returns:
            Tuple of (matched_skills, missing_skills)
        """
        resume_skills = set(SkillMatcher.extract_skills_from_text(resume_text))
        job_skills = set(SkillMatcher.extract_skills_from_text(job_text))
        
        matched_skills = list(resume_skills & job_skills)  # Intersection
        missing_skills = list(job_skills - resume_skills)  # Difference
        
        return sorted(matched_skills), sorted(missing_skills)


class KeywordAnalyzer:
    """Analyze and extract important keywords."""
    
    # Stop words to ignore
    STOP_WORDS = set(stopwords.words('english'))
    
    # Common words that should be ignored even if not in stopwords
    CUSTOM_STOP_WORDS = {
        'resume', 'cv', 'job', 'position', 'role', 'experience',
        'background', 'description', 'requirements', 'candidate',
        'skills', 'education', 'work', 'etc', 'company', 'organization'
    }
    
    @staticmethod
    def extract_keywords(text: str, top_n: int = 20) -> List[str]:
        """Extract top keywords from text."""
        # Tokenize and convert to lowercase
        tokens = word_tokenize(text.lower())
        
        # Filter: remove stop words, short words, non-alphabetic
        filtered = [
            token for token in tokens
            if token not in KeywordAnalyzer.STOP_WORDS
            and token not in KeywordAnalyzer.CUSTOM_STOP_WORDS
            and len(token) > 2
            and token.isalpha()
        ]
        
        # Count frequency and get top words
        counter = Counter(filtered)
        keywords = [word for word, _ in counter.most_common(top_n)]
        
        return keywords
    
    @staticmethod
    def find_missing_keywords(resume_text: str, job_text: str, top_n: int = 15) -> List[str]:
        """Find important keywords in job description not in resume."""
        resume_keywords = set(KeywordAnalyzer.extract_keywords(resume_text, top_n * 2))
        job_keywords = KeywordAnalyzer.extract_keywords(job_text, top_n)
        
        missing = [kw for kw in job_keywords if kw not in resume_keywords]
        return missing[:top_n]


class ATSScoreCalculator:
    """Calculate ATS (Applicant Tracking System) score."""
    
    @staticmethod
    def calculate_score(resume_text: str, job_text: str, matched_skills: List[str]) -> int:
        """
        Calculate ATS score from 0-100.
        
        Factors:
        - Skill matching (40%)
        - Keyword presence (30%)
        - Content length and structure (20%)
        - Format quality (10%)
        """
        score = 0
        
        # Factor 1: Skill Matching (40 points max)
        resume_skills = set(SkillMatcher.extract_skills_from_text(resume_text))
        job_skills = set(SkillMatcher.extract_skills_from_text(job_text))
        
        if job_skills:
            skill_match_ratio = len(matched_skills) / len(job_skills)
            score += min(40, int(skill_match_ratio * 40))
        else:
            score += 20  # Partial credit if no skills found in job desc
        
        # Factor 2: Keyword Presence (30 points max)
        job_keywords = set(KeywordAnalyzer.extract_keywords(job_text))
        resume_keywords = set(KeywordAnalyzer.extract_keywords(resume_text))
        keyword_overlap = len(job_keywords & resume_keywords)
        
        if job_keywords:
            keyword_ratio = keyword_overlap / len(job_keywords)
            score += min(30, int(keyword_ratio * 30))
        
        # Factor 3: Content Structure (20 points max)
        resume_sentences = len(sent_tokenize(resume_text))
        resume_words = len(resume_text.split())
        
        # Good resume has 300-1000 words and 10+ sentences
        if 300 <= resume_words <= 1000 and resume_sentences >= 10:
            score += 20
        elif 200 <= resume_words <= 1200 and resume_sentences >= 5:
            score += 15
        elif resume_words >= 100:
            score += 10
        
        # Factor 4: Format Quality (10 points max)
        # Check for common good formatting indicators
        formatting_points = 0
        
        if '\n' in resume_text[100:]:  # Has line breaks (structured)
            formatting_points += 3
        if any(char in resume_text for char in ['•', '-', '*', '+']):  # Has bullets
            formatting_points += 4
        if '@' in resume_text:  # Has email
            formatting_points += 2
        if any(digit.isdigit() for digit in resume_text):  # Has numbers (years, etc)
            formatting_points += 1
        
        score += min(10, formatting_points)
        
        # Ensure score is between 0 and 100
        return min(100, max(0, score))


class StrengthWeaknessAnalyzer:
    """Analyze resume strengths and weaknesses."""
    
    @staticmethod
    def analyze_strengths(resume_text: str, job_text: str) -> List[str]:
        """Identify resume strengths relative to job requirements."""
        strengths = []
        
        resume_lower = resume_text.lower()
        job_lower = job_text.lower()
        
        # Strength indicators
        strength_patterns = [
            (r'\b(?:led|managed|directed|oversaw|supervised)\b', "Leadership experience"),
            (r'\b(?:improved|optimized|increased|achieved|delivered)\b.*\d+%', "Quantified achievements"),
            (r'\b(?:awarded|won|recognized|certified)\b', "Certifications/Awards"),
            (r'\d+\+\s*(?:years?|month)', "Substantial experience"),
            (r'\b(?:phd|master|bachelor)\b', "Advanced education"),
            (r'(?:python|java|javascript|c\+\+|go|rust)', "Multiple programming languages"),
        ]
        
        for pattern, strength_text in strength_patterns:
            if re.search(pattern, resume_lower, re.IGNORECASE):
                strengths.append(strength_text)
        
        # Check for job requirement matches
        job_keywords = KeywordAnalyzer.extract_keywords(job_lower)
        resume_keywords = KeywordAnalyzer.extract_keywords(resume_lower)
        
        if len(set(job_keywords) & set(resume_keywords)) > len(job_keywords) * 0.5:
            strengths.append("Strong keyword alignment with job")
        
        return list(set(strengths[:8]))  # Remove duplicates, max 8
    
    @staticmethod
    def analyze_weaknesses(resume_text: str, job_text: str) -> List[str]:
        """Identify resume weaknesses."""
        weaknesses = []
        
        resume_lower = resume_text.lower()
        job_lower = job_text.lower()
        
        # Weakness indicators
        if len(resume_text.split()) < 300:
            weaknesses.append("Resume is too brief (aim for 300+ words)")
        
        if resume_text.count('\n') < 5:
            weaknesses.append("Poor formatting/structure")
        
        if '@' not in resume_text:
            weaknesses.append("Missing email address")
        
        if not re.search(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', resume_text):
            weaknesses.append("Missing phone number")
        
        # Check for missing job keywords
        job_keywords = set(KeywordAnalyzer.extract_keywords(job_lower))
        resume_keywords = set(KeywordAnalyzer.extract_keywords(resume_lower))
        missing_keywords = job_keywords - resume_keywords
        
        if len(missing_keywords) > len(job_keywords) * 0.5:
            weaknesses.append(f"Missing key job requirements ({len(missing_keywords)} keywords)")
        
        # Check for weak language
        weak_words = ['responsible for', 'helped with', 'was involved in', 'worked on']
        weak_count = sum(resume_text.lower().count(word) for word in weak_words)
        if weak_count > 5:
            weaknesses.append("Using passive/weak language instead of action verbs")
        
        # Check for specific missing skills if evident in job desc
        if 'python' in job_lower and 'python' not in resume_lower:
            weaknesses.append("Missing Python (required skill)")
        
        return list(set(weaknesses[:8]))  # Remove duplicates, max 8


class RecommendationGenerator:
    """Generate AI-powered recommendations using Google Generative AI."""
    
    @staticmethod
    def generate_suggestions(resume_text: str, job_text: str, matched_skills: List[str],
                           missing_skills: List[str]) -> List[str]:
        """
        Generate improvement suggestions using AI.
        Falls back to basic suggestions if API is unavailable.
        """
        # Try to use API if configured
        if config.GOOGLE_API_KEY:
            try:
                return RecommendationGenerator._generate_with_ai(
                    resume_text, job_text, matched_skills, missing_skills
                )
            except Exception as e:
                print(f"AI API error: {e}. Using basic suggestions.")
        
        # Fallback to basic suggestions
        return RecommendationGenerator._generate_basic_suggestions(
            resume_text, job_text, matched_skills, missing_skills
        )
    
    @staticmethod
    def _generate_with_ai(resume_text: str, job_text: str, 
                         matched_skills: List[str], missing_skills: List[str]) -> List[str]:
        """Generate suggestions using Google Generative AI."""
        try:
            genai.configure(api_key=config.GOOGLE_API_KEY)
            model = genai.GenerativeModel(config.API_MODEL)
            
            prompt = f"""Analyze this resume against a job description and provide 5-7 specific, 
actionable suggestions to improve the match. Keep each suggestion to 1-2 sentences.

RESUME:
{resume_text[:1000]}

JOB DESCRIPTION:
{job_text[:1000]}

MATCHED SKILLS: {', '.join(matched_skills[:5])}
MISSING SKILLS: {', '.join(missing_skills[:5])}

Provide only the suggestions, one per line, starting with numbered list."""
            
            response = model.generate_content(prompt)
            suggestions = response.text.split('\n')
            suggestions = [s.strip() for s in suggestions if s.strip() and len(s) > 10]
            
            return suggestions[:7]
        except Exception as e:
            raise Exception(f"AI generation failed: {str(e)}")
    
    @staticmethod
    def _generate_basic_suggestions(resume_text: str, job_text: str,
                                   matched_skills: List[str], missing_skills: List[str]) -> List[str]:
        """Generate basic suggestions without AI."""
        suggestions = []
        
        # Suggestion 1: Add missing skills
        if missing_skills:
            top_missing = missing_skills[:3]
            suggestions.append(
                f"Add prominent mention of: {', '.join(top_missing)}. "
                f"Highlight any relevant experience with these technologies."
            )
        
        # Suggestion 2: Use action verbs
        weak_verbs = ['worked', 'helped', 'responsible']
        if any(verb in resume_text.lower() for verb in weak_verbs):
            suggestions.append(
                "Replace weak verbs (worked, helped) with powerful action verbs "
                "(led, developed, implemented, designed, architected)."
            )
        
        # Suggestion 3: Quantify achievements
        if '%' not in resume_text and '+' not in resume_text:
            suggestions.append(
                "Add quantifiable metrics to achievements. Example: 'Improved performance by 40%' "
                "instead of 'Improved performance'."
            )
        
        # Suggestion 4: Add relevant certifications
        if 'aws' in job_text.lower() and 'aws' not in resume_text.lower():
            suggestions.append(
                "Consider adding AWS certifications or cloud platform experience "
                "to match job requirements."
            )
        
        # Suggestion 5: Improve formatting
        if resume_text.count('\n') < 10:
            suggestions.append(
                "Improve resume structure with clear sections (Education, Skills, Experience, Projects). "
                "Use bullet points for better readability."
            )
        
        # Suggestion 6: Add specific projects
        if 'project' not in resume_text.lower():
            suggestions.append(
                "Add a Projects section showcasing relevant work that demonstrates "
                "the skills required for this position."
            )
        
        # Suggestion 7: Tailor to role
        if matched_skills:
            suggestions.append(
                f"Emphasize your {', '.join(matched_skills[:3])} skills prominently, "
                f"as these are key requirements for the role."
            )
        
        return suggestions[:7]
    
    @staticmethod
    def generate_rewritten_bullets(resume_text: str, matched_skills: List[str]) -> List[str]:
        """
        Generate stronger versions of bullet points.
        """
        # Extract bullet points
        bullet_pattern = r'[-•*+]\s+(.+?)(?=[-•*+]|$)'
        bullets = re.findall(bullet_pattern, resume_text, re.MULTILINE)
        
        if not bullets:
            # Fallback if no bullets found
            sentences = sent_tokenize(resume_text)
            bullets = [s for s in sentences if len(s) > 20][:5]
        
        rewritten = []
        
        action_verbs = {
            'worked': 'Developed', 'helped': 'Contributed to', 'responsible': 'Led',
            'involved': 'Engineered', 'used': 'Leveraged', 'created': 'Architected',
            'made': 'Delivered', 'did': 'Executed', 'had': 'Owned'
        }
        
        for bullet in bullets[:5]:
            text = bullet.strip()
            
            # Replace weak verbs
            for weak, strong in action_verbs.items():
                pattern = r'\b' + weak + r'\b'
                text = re.sub(pattern, strong, text, count=1, flags=re.IGNORECASE)
            
            # Add metric if missing
            if '%' not in text and not re.search(r'\d+[KM]?', text):
                text += f" (by leveraging {', '.join(matched_skills[:2])})"
            
            if text and len(text) > 10:
                rewritten.append(text[:150])
        
        return rewritten[:5]
    
    @staticmethod
    def recommend_job_roles(resume_text: str, matched_skills: List[str]) -> List[str]:
        """Recommend suitable job roles based on skills."""
        resume_lower = resume_text.lower()
        roles = []
        
        # Role mapping based on skills
        role_mapping = {
            'Full Stack Developer': ['python', 'javascript', 'java', 'react', 'django', 'nodejs'],
            'Data Scientist': ['python', 'machine_learning', 'pandas', 'data_science', 'statistical'],
            'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'jenkins', 'terraform', 'ci/cd'],
            'Frontend Developer': ['javascript', 'react', 'vue', 'angular', 'html', 'css'],
            'Backend Developer': ['python', 'java', 'nodejs', 'django', 'flask', 'express'],
            'Cloud Architect': ['aws', 'azure', 'gcp', 'cloud', 'infrastructure'],
            'ML Engineer': ['machine_learning', 'tensorflow', 'pytorch', 'deep_learning'],
            'Security Engineer': ['security', 'cryptography', 'penetration', 'firewall'],
            'Solutions Architect': ['architecture', 'design', 'leadership', 'technical'],
            'Technical Lead': ['leadership', 'management', 'experience', 'skilled'],
        }
        
        for role, role_skills in role_mapping.items():
            # Count matching skills
            matches = sum(1 for skill in role_skills if skill in matched_skills or skill in resume_lower)
            
            if matches >= 3:
                roles.append((role, matches))
        
        # Sort by number of matches and return top 5
        roles.sort(key=lambda x: x[1], reverse=True)
        return [role for role, _ in roles[:5]]
