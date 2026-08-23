"""
Database module for AI Resume Analyzer.
Handles SQLite operations for storing and retrieving analysis data.
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import os
from config import config


class Database:
    """SQLite database handler for analysis storage and retrieval."""
    
    def __init__(self, db_path: str = None):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path or config.DB_PATH
        
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.dirname(self.db_path) or '.'
        if upload_dir and not os.path.exists(upload_dir):
            os.makedirs(upload_dir, exist_ok=True)
        
        self.init_db()
    
    def get_connection(self) -> sqlite3.Connection:
        """Create and return database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    def init_db(self):
        """Initialize database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Analyses table - stores analysis records
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resume_name TEXT NOT NULL,
                resume_text TEXT NOT NULL,
                resume_data JSON,
                job_description TEXT NOT NULL,
                matching_score INTEGER,
                matched_skills JSON,
                missing_skills JSON,
                missing_keywords JSON,
                strengths JSON,
                weaknesses JSON,
                suggestions JSON,
                rewritten_bullets JSON,
                recommended_roles JSON,
                processed BOOLEAN DEFAULT 0
            )
        ''')
        
        # Extracted resume data table - for faster lookups
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS extracted_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER UNIQUE,
                name TEXT,
                email TEXT,
                phone TEXT,
                education JSON,
                skills JSON,
                experience JSON,
                projects JSON,
                certifications JSON,
                FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
            )
        ''')
        
        # Statistics table - for dashboard analytics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE DEFAULT CURRENT_DATE,
                total_analyses INTEGER DEFAULT 0,
                avg_score REAL DEFAULT 0,
                total_resumes_uploaded INTEGER DEFAULT 0,
                UNIQUE(date)
            )
        ''')
        
        # Create indices for better query performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_created ON analyses(created_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_analyses_score ON analyses(matching_score)')
        
        conn.commit()
        conn.close()
    
    def save_analysis(self, analysis_data: Dict) -> int:
        """
        Save analysis results to database.
        
        Args:
            analysis_data: Dictionary containing all analysis fields
            
        Returns:
            ID of the newly created analysis record
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO analyses (
                    resume_name, resume_text, resume_data, job_description,
                    matching_score, matched_skills, missing_skills, missing_keywords,
                    strengths, weaknesses, suggestions, rewritten_bullets,
                    recommended_roles, processed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                analysis_data.get('resume_name', 'resume'),
                analysis_data.get('resume_text', ''),
                json.dumps(analysis_data.get('resume_data', {})),
                analysis_data.get('job_description', ''),
                analysis_data.get('matching_score', 0),
                json.dumps(analysis_data.get('matched_skills', [])),
                json.dumps(analysis_data.get('missing_skills', [])),
                json.dumps(analysis_data.get('missing_keywords', [])),
                json.dumps(analysis_data.get('strengths', [])),
                json.dumps(analysis_data.get('weaknesses', [])),
                json.dumps(analysis_data.get('suggestions', [])),
                json.dumps(analysis_data.get('rewritten_bullets', [])),
                json.dumps(analysis_data.get('recommended_roles', [])),
                analysis_data.get('processed', True)
            ))
            
            analysis_id = cursor.lastrowid
            
            # Save extracted resume data
            if 'resume_data' in analysis_data:
                resume_data = analysis_data['resume_data']
                cursor.execute('''
                    INSERT INTO extracted_data (
                        analysis_id, name, email, phone, education,
                        skills, experience, projects, certifications
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    analysis_id,
                    resume_data.get('name', ''),
                    resume_data.get('email', ''),
                    resume_data.get('phone', ''),
                    json.dumps(resume_data.get('education', [])),
                    json.dumps(resume_data.get('skills', [])),
                    json.dumps(resume_data.get('experience', [])),
                    json.dumps(resume_data.get('projects', [])),
                    json.dumps(resume_data.get('certifications', []))
                ))
            
            conn.commit()
            return analysis_id
        
        except Exception as e:
            conn.rollback()
            raise Exception(f"Error saving analysis: {str(e)}")
        finally:
            conn.close()
    
    def get_analysis(self, analysis_id: int) -> Optional[Dict]:
        """Retrieve a specific analysis by ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM analyses WHERE id = ?', (analysis_id,))
            row = cursor.fetchone()
            
            if row:
                analysis = dict(row)
                # Parse JSON fields
                analysis['resume_data'] = json.loads(analysis['resume_data'])
                analysis['matched_skills'] = json.loads(analysis['matched_skills'])
                analysis['missing_skills'] = json.loads(analysis['missing_skills'])
                analysis['missing_keywords'] = json.loads(analysis['missing_keywords'])
                analysis['strengths'] = json.loads(analysis['strengths'])
                analysis['weaknesses'] = json.loads(analysis['weaknesses'])
                analysis['suggestions'] = json.loads(analysis['suggestions'])
                analysis['rewritten_bullets'] = json.loads(analysis['rewritten_bullets'])
                analysis['recommended_roles'] = json.loads(analysis['recommended_roles'])
                return analysis
            return None
        finally:
            conn.close()
    
    def get_all_analyses(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Retrieve all analyses with pagination."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, created_at, resume_name, matching_score, job_description
                FROM analyses
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
    
    def delete_analysis(self, analysis_id: int) -> bool:
        """Delete an analysis record."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('DELETE FROM analyses WHERE id = ?', (analysis_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            conn.rollback()
            raise Exception(f"Error deleting analysis: {str(e)}")
        finally:
            conn.close()
    
    def get_statistics(self) -> Dict:
        """Get dashboard statistics."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT COUNT(*) as total FROM analyses')
            total_analyses = cursor.fetchone()['total']
            
            cursor.execute('SELECT AVG(matching_score) as avg FROM analyses')
            avg_score = cursor.fetchone()['avg'] or 0
            
            cursor.execute('''
                SELECT DATE(created_at) as date, COUNT(*) as count
                FROM analyses
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at) DESC
                LIMIT 30
            ''')
            
            daily_analyses = [dict(row) for row in cursor.fetchall()]
            
            return {
                'total_analyses': total_analyses,
                'average_score': round(avg_score, 2),
                'daily_analyses': daily_analyses
            }
        finally:
            conn.close()
    
    def search_analyses(self, query: str, limit: int = 20) -> List[Dict]:
        """Search analyses by resume name or job description."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            search_term = f"%{query}%"
            cursor.execute('''
                SELECT id, created_at, resume_name, matching_score
                FROM analyses
                WHERE resume_name LIKE ? OR job_description LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (search_term, search_term, limit))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()


# Create global database instance
db = Database()
