"""
Main Flask Application for AI Resume Analyzer & Job Matcher
Handles routing, file uploads, analysis requests, and history management.
"""

import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config import config
from database import db
from utils import FileProcessor, TextProcessor, DataValidator, ResumeParser
from ai_analyzer import (
    SkillMatcher, KeywordAnalyzer, ATSScoreCalculator,
    StrengthWeaknessAnalyzer, RecommendationGenerator
)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config)

# Configure file uploads
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Enable CORS
CORS(app, origins=config.CORS_ORIGINS)


# ============= STATIC FILE ROUTES =============

@app.route('/')
def index():
    """Serve home page."""
    return send_from_directory('frontend', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files from frontend folder."""
    if path.endswith('.html'):
        return send_from_directory('frontend', path)
    elif path.startswith('css/'):
        return send_from_directory('frontend/css', path.replace('css/', ''))
    elif path.startswith('js/'):
        return send_from_directory('frontend/js', path.replace('js/', ''))
    elif path.startswith('uploads/'):
        return send_from_directory(app.config['UPLOAD_FOLDER'], path.replace('uploads/', ''))
    return send_from_directory('frontend', path), 404


# ============= API ROUTES =============

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """
    Handle resume file upload.
    Accepts PDF, DOCX, DOC, TXT files.
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not FileProcessor.allowed_file(file.filename):
            return jsonify({
                'error': f'Unsupported file type. Allowed: {", ".join(FileProcessor.ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filename = f"{datetime.now().timestamp()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Extract text
        resume_text = FileProcessor.extract_text_from_file(file_path)
        
        # Validate
        is_valid, message = DataValidator.validate_resume_text(resume_text)
        if not is_valid:
            os.remove(file_path)
            return jsonify({'error': message}), 400
        
        # Parse resume
        resume_data = ResumeParser.parse_resume(resume_text)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'resume_text': resume_text,
            'resume_data': resume_data,
            'message': 'Resume uploaded and processed successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/extract-resume', methods=['POST'])
def extract_resume():
    """
    Extract resume information from text.
    Supports both uploaded files and pasted text.
    """
    try:
        data = request.get_json()
        resume_text = data.get('resume_text', '').strip()
        
        if not resume_text:
            return jsonify({'error': 'Resume text is empty'}), 400
        
        # Validate
        is_valid, message = DataValidator.validate_resume_text(resume_text)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Parse resume
        resume_data = ResumeParser.parse_resume(resume_text)
        
        return jsonify({
            'success': True,
            'resume_data': resume_data,
            'message': 'Resume extracted successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Main analysis endpoint.
    Compares resume against job description and provides comprehensive analysis.
    """
    try:
        data = request.get_json()
        resume_text = data.get('resume_text', '').strip()
        job_description = data.get('job_description', '').strip()
        resume_name = data.get('resume_name', 'Resume')
        
        # Validate inputs
        if not resume_text:
            return jsonify({'error': 'Resume text is empty'}), 400
        if not job_description:
            return jsonify({'error': 'Job description is empty'}), 400
        
        is_valid, msg = DataValidator.validate_resume_text(resume_text)
        if not is_valid:
            return jsonify({'error': msg}), 400
        
        is_valid, msg = DataValidator.validate_job_description(job_description)
        if not is_valid:
            return jsonify({'error': msg}), 400
        
        # Extract and parse resume
        resume_data = ResumeParser.parse_resume(resume_text)
        
        # Perform analysis
        
        # 1. Skill Matching
        matched_skills, missing_skills = SkillMatcher.match_skills(resume_text, job_description)
        
        # 2. Keyword Analysis
        missing_keywords = KeywordAnalyzer.find_missing_keywords(resume_text, job_description)
        
        # 3. Calculate ATS Score
        matching_score = ATSScoreCalculator.calculate_score(
            resume_text, job_description, matched_skills
        )
        
        # 4. Analyze Strengths & Weaknesses
        strengths = StrengthWeaknessAnalyzer.analyze_strengths(resume_text, job_description)
        weaknesses = StrengthWeaknessAnalyzer.analyze_weaknesses(resume_text, job_description)
        
        # 5. Generate Suggestions
        suggestions = RecommendationGenerator.generate_suggestions(
            resume_text, job_description, matched_skills, missing_skills
        )
        
        # 6. Rewrite Bullets
        rewritten_bullets = RecommendationGenerator.generate_rewritten_bullets(
            resume_text, matched_skills
        )
        
        # 7. Recommend Roles
        recommended_roles = RecommendationGenerator.recommend_job_roles(
            resume_text, matched_skills
        )
        
        # Prepare analysis result
        analysis_result = {
            'resume_name': resume_name,
            'resume_text': resume_text,
            'resume_data': resume_data,
            'job_description': job_description,
            'matching_score': matching_score,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'missing_keywords': missing_keywords,
            'strengths': strengths,
            'weaknesses': weaknesses,
            'suggestions': suggestions,
            'rewritten_bullets': rewritten_bullets,
            'recommended_roles': recommended_roles,
            'timestamp': datetime.now().isoformat()
        }
        
        # Save to database
        analysis_id = db.save_analysis(analysis_result)
        analysis_result['id'] = analysis_id
        
        return jsonify({
            'success': True,
            'analysis': analysis_result,
            'message': 'Analysis completed successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get analysis history with pagination."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        offset = (page - 1) * limit
        
        analyses = db.get_all_analyses(limit=limit, offset=offset)
        
        return jsonify({
            'success': True,
            'analyses': analyses,
            'page': page,
            'limit': limit,
            'message': 'History retrieved successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analysis/<int:analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """Get specific analysis by ID."""
    try:
        analysis = db.get_analysis(analysis_id)
        
        if not analysis:
            return jsonify({'error': 'Analysis not found'}), 404
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'message': 'Analysis retrieved successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analysis/<int:analysis_id>', methods=['DELETE'])
def delete_analysis(analysis_id):
    """Delete an analysis record."""
    try:
        if db.delete_analysis(analysis_id):
            return jsonify({
                'success': True,
                'message': 'Analysis deleted successfully'
            }), 200
        else:
            return jsonify({'error': 'Analysis not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get dashboard statistics."""
    try:
        stats = db.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'message': 'Statistics retrieved successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/search', methods=['GET'])
def search():
    """Search analyses by query."""
    try:
        query = request.args.get('q', '', type=str)
        
        if not query or len(query) < 2:
            return jsonify({'error': 'Query too short (minimum 2 characters)'}), 400
        
        results = db.search_analyses(query)
        
        return jsonify({
            'success': True,
            'results': results,
            'query': query,
            'message': f'Found {len(results)} results'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/sample-resume', methods=['GET'])
def get_sample_resume():
    """Get sample resume for testing."""
    try:
        sample_path = 'samples/sample_resume.txt'
        if os.path.exists(sample_path):
            with open(sample_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return jsonify({
                'success': True,
                'content': content,
                'message': 'Sample resume retrieved'
            }), 200
        else:
            return jsonify({'error': 'Sample resume not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/sample-job', methods=['GET'])
def get_sample_job():
    """Get sample job description for testing."""
    try:
        sample_path = 'samples/sample_job.txt'
        if os.path.exists(sample_path):
            with open(sample_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return jsonify({
                'success': True,
                'content': content,
                'message': 'Sample job description retrieved'
            }), 200
        else:
            return jsonify({'error': 'Sample job description not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= ERROR HANDLERS =============

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors."""
    return jsonify({'error': 'File too large (maximum 16MB)'}), 413


# ============= APPLICATION STARTUP =============

if __name__ == '__main__':
    print("\n" + "="*60)
    print("AI Resume Analyzer & Job Matcher")
    print("="*60)
    print(f"\n✓ Starting Flask server...")
    print(f"✓ Database: {config.DB_PATH}")
    print(f"✓ Upload folder: {config.UPLOAD_FOLDER}")
    print(f"✓ Debug mode: {config.DEBUG}")
    print(f"\n🚀 Server running at http://localhost:{config.SERVER_PORT}")
    print(f"📖 Open your browser and navigate to http://localhost:{config.SERVER_PORT}")
    print("\n" + "="*60 + "\n")
    
    app.run(
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        debug=config.DEBUG
    )
