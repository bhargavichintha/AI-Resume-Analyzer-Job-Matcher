# AI Resume Analyzer & Job Matcher

A modern, intelligent web application that analyzes resumes against job descriptions using AI/NLP to provide detailed matching scores, skill analysis, and improvement suggestions.

## Features

✨ **Core Features:**
- 📄 Resume upload in PDF/DOCX format
- 🔍 Intelligent resume information extraction
- 📋 Job description analysis
- 🤖 AI-powered resume-to-job matching
- 📊 ATS-style scoring (0-100)
- 🎯 Skill matching and gap analysis
- 💡 AI-generated improvement suggestions
- ✍️ Bullet point rewriting for impact
- 👔 Job role recommendations
- 💾 Analysis history with SQLite

## 🎨 UI Features
- Modern, responsive dashboard
- Progress bars and visual indicators
- Interactive charts with Chart.js
- Professional card layouts
- Smooth animations and loading states
- Mobile-friendly design

## Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript ES6
- **Backend:** Python Flask
- **AI/NLP:** SpaCy, Transformers, VADER Sentiment
- **Database:** SQLite3
- **Charts:** Chart.js
- **API:** Google Generative AI (Gemini)

## Project Structure

```
AI Resume Analyzer & Job Matcher/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── ai_analyzer.py         # AI/NLP analysis module
│   ├── database.py            # Database operations
│   └── utils.py               # Utility functions
├── frontend/
│   ├── index.html             # Home page
│   ├── upload.html            # Resume upload page
│   ├── analyze.html           # Job description & analysis page
│   ├── results.html           # Results dashboard
│   ├── history.html           # Analysis history
│   ├── css/
│   │   ├── style.css          # Main stylesheet
│   │   └── dashboard.css      # Dashboard styles
│   └── js/
│       ├── app.js             # Main JavaScript
│       ├── upload.js          # Upload handling
│       ├── analyze.js         # Analysis logic
│       └── chart-config.js    # Chart configurations
├── uploads/                   # Resume uploads folder
├── samples/
│   ├── sample_resume.txt      # Sample resume
│   └── sample_job.txt         # Sample job description
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── .env                       # Environment variables (not in git)
└── README.md                 # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Step 1: Clone/Download the Project

```bash
cd "d:\AI Resume Analyzer & Job Matcher"
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt

# If spaCy models don't install automatically, run:
python -m spacy download en_core_web_sm
```

### Step 4: Setup Environment Variables

```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your Google Generative AI API key
# Or use any other LLM API key you prefer
```

Get your free API key from: [Google AI Studio](https://makersuite.google.com/app/apikey)

### Step 5: Run the Application

```bash
python backend/app.py
```

The application will start at: **http://localhost:5000**

## Usage

### 1. Home Page
- Overview of features
- Quick start guide
- Link to upload resume

### 2. Upload Resume
- Click "Upload Resume" button
- Select PDF/DOCX file
- Or paste text directly
- Application extracts: name, education, skills, experience, projects, certifications

### 3. Analyze Resume
- Paste job description or upload
- Click "Analyze"
- System compares resume against job requirements

### 4. View Results
- **Matching Score:** 0-100 ATS-style score
- **Matched Skills:** Skills present in both resume and job description
- **Missing Skills:** Required skills not in resume
- **Missing Keywords:** Important keywords to add
- **Strengths:** What's good in the resume
- **Weaknesses:** Areas for improvement
- **Suggestions:** AI-generated improvement tips
- **Rewritten Bullets:** Enhanced bullet points
- **Job Roles:** Recommended positions matching skills

### 5. View History
- All previous analyses
- Compare results
- Export data

## API Endpoints

```
POST   /api/upload-resume         - Upload resume file
POST   /api/extract-resume        - Extract resume data
POST   /api/analyze               - Analyze resume vs job description
GET    /api/history               - Get analysis history
GET    /api/analysis/<id>         - Get specific analysis
DELETE /api/analysis/<id>         - Delete analysis
GET    /api/statistics            - Get statistics
```

## File Descriptions

### Backend Files

**app.py**
- Main Flask application
- Route handlers
- Request/response processing
- Static file serving

**config.py**
- Environment configuration
- Database settings
- Upload settings
- API configuration

**ai_analyzer.py**
- Resume extraction using spaCy
- Job description parsing
- Skill matching algorithm
- ATS score calculation
- AI suggestions using Gemini API
- Sentiment analysis for strengths/weaknesses

**database.py**
- SQLite database operations
- Analysis history storage
- Data retrieval methods
- Database initialization

**utils.py**
- File handling (PDF/DOCX extraction)
- Text preprocessing
- Data validation
- Helper functions

### Frontend Files

**index.html**
- Home page
- Feature showcase
- Navigation

**upload.html**
- Resume upload interface
- File validation
- Preview resume data

**analyze.html**
- Job description input
- Analysis trigger
- Loading animation

**results.html**
- Results dashboard
- Skill matching cards
- Score visualization
- AI suggestions display

**history.html**
- Analysis history
- Previous results
- Comparison view

**CSS/JS Files**
- Responsive design
- Interactive elements
- Chart rendering
- Form validation
- API communication

## Sample Data

### Sample Resume
Located in `samples/sample_resume.txt` - Contains:
- Name, contact info
- Education
- Skills
- Experience
- Projects
- Certifications

### Sample Job Description
Located in `samples/sample_job.txt` - Contains:
- Job title
- Job responsibilities
- Required skills
- Qualifications
- Experience level

Use these to test the application immediately without needing a real resume.

## Configuration

### Environment Variables (.env)

```env
# API Configuration
GOOGLE_API_KEY=your_api_key_here
API_MODEL=gemini-pro

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key

# Database
DB_PATH=./analysis.db
UPLOAD_FOLDER=./uploads
MAX_CONTENT_LENGTH=16777216  # 16MB

# Application
MIN_SCORE_THRESHOLD=40
```

### requirements.txt

All dependencies specified for easy installation.

## Features in Detail

### 1. Resume Extraction
- Extracts text from PDF/DOCX using python-docx and PyPDF2
- Uses spaCy NLP for information extraction
- Identifies: name, email, phone, education, skills, experience

### 2. Resume Analysis
- Tokenizes and processes resume text
- Extracts key entities and relationships
- Analyzes writing quality and structure

### 3. Job Matching
- Compares resume skills with job requirements
- Calculates similarity scores
- Identifies skill gaps

### 4. ATS Score Calculation
- Evaluates resume format and content
- Checks keyword presence
- Calculates 0-100 score
- Breaks down by category

### 5. AI Suggestions
- Uses Google Generative AI (Gemini)
- Generates improvement suggestions
- Rewrites bullet points
- Recommends skills to add
- Suggests relevant job roles

### 6. History & Analytics
- Saves all analyses to SQLite
- Tracks improvement over time
- Provides statistics
- Enables comparison of multiple analyses

## Error Handling

The application includes:
- File upload validation
- Text input validation
- Error messages for failed operations
- Graceful error recovery
- Comprehensive logging

## Security

- Environment variables for API keys (never hardcoded)
- File upload size limits
- Input sanitization
- CSRF protection on forms
- Secure session handling

## Performance Optimization

- Efficient file processing
- Database indexing
- Frontend caching
- Lazy loading of results
- Optimized API calls

## Troubleshooting

### Port Already in Use
```bash
# Change port in app.py
if __name__ == '__main__':
    app.run(debug=True, port=5001)
```

### spaCy Model Not Found
```bash
python -m spacy download en_core_web_sm
```

### API Key Issues
- Verify .env file exists
- Check API key is valid
- Ensure GOOGLE_API_KEY is set correctly

### File Upload Errors
- Check file is PDF or DOCX
- Verify file size < 16MB
- Ensure uploads/ folder exists

## Future Enhancements

- 📱 Mobile app (React Native)
- 🌐 Multiple language support
- 📧 Email results
- 🔐 User authentication
- ☁️ Cloud storage integration
- 📊 Advanced analytics
- 🤖 Fine-tuned ML models
- ⚡ Real-time collaboration

## Contributing

This is a complete project ready for learning and deployment. Feel free to extend and customize based on your needs.

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, refer to the documentation or check the code comments for detailed explanations.

---

**Created with ❤️ for Final-Year College Projects and Portfolio Building**

Made beginner-friendly with professional-grade features and comprehensive documentation.
