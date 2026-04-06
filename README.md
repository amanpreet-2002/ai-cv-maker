# 🤖 AI Resume Generator

An intelligent web application that uses OpenAI to automatically generate tailored resumes based on job descriptions. The app reads old resumes from PDF files and creates optimized versions that match specific job requirements.

## Features

✨ **Smart Resume Generation**
- Analyzes job descriptions to identify key requirements
- Extracts and preserves relevant experience from existing resumes
- Optimizes language and structure for ATS (Applicant Tracking Systems)
- Tailors skills and achievements to match job postings

📄 **Multiple Format Support**
- Generate resumes in PDF format
- Generate resumes in DOCX format  
- Download both formats simultaneously

📖 **PDF Resume Reading**
- Upload old resumes as PDF files
- Automatic text extraction using PyPDF2
- OCR fallback for scanned documents
- Instant preview of extracted content

🎨 **Beautiful Web Interface**
- Modern, responsive UI
- Drag-and-drop file upload
- Real-time preview of generated resumes
- Step-by-step guided workflow

⚡ **OpenAI Integration**
- Uses GPT-4 for intelligent resume optimization
- Maintains accuracy while improving alignment
- Structured JSON output for consistent formatting

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (Get one from https://platform.openai.com/)
- Flask 2.3+
- Tesseract OCR (optional, for scanned PDFs)

## Installation

### 1. Clone or Download the Project

```bash
cd path/to/mp
```

### 2. Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenAI API key
# Windows: notepad .env
# macOS/Linux: nano .env
```

Add your OpenAI API key:
```
OPENAI_API_KEY=sk-your_actual_api_key_here
```

### 5. Optional: Install Tesseract (for OCR support)

**Windows:**
- Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
- Install and note the installation path
- Add to your .env file: `TESSERACT_PATH=C:/Program Files/Tesseract-OCR`

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## Usage

### 1. Start the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### 2. Using the Web Interface

**Step 1: Upload Your Resume**
- Click the upload area or drag-and-drop a PDF file
- The app will extract and preview the content
- Edit if needed

**Step 2: Paste Job Description**
- Copy-paste the job description you're targeting
- Include job title, responsibilities, required skills, and qualifications

**Step 3: Generate Resume**
- Choose output format (PDF, DOCX, or Both)
- Click "Preview Resume" to see the AI-generated version
- Click "Generate & Download" to save your resume

## Project Structure

```
mp/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
├── utils/
│   ├── __init__.py
│   ├── pdf_reader.py     # PDF extraction utilities
│   ├── resume_generator.py  # OpenAI integration
│   └── document_generator.py # PDF/DOCX generation
├── templates/
│   └── index.html        # Web interface
└── static/
    ├── style.css         # UI styling
    └── script.js         # Frontend JavaScript
```

## API Endpoints

### Upload Resume
- **POST** `/api/upload-resume`
- Accepts PDF file upload
- Returns extracted resume text

### Preview Resume
- **POST** `/api/preview-resume`
- Body: `{ job_description, old_resume }`
- Returns: Generated resume data as JSON

### Generate Resume
- **POST** `/api/generate-resume`
- Body: `{ job_description, old_resume, format }`
- Format options: `pdf`, `docx`, `both`
- Returns: Generated resume file for download

### Health Check
- **GET** `/health`
- Returns: `{ "status": "healthy" }`

## Configuration

### Flask Settings

Edit `app.py` to modify:
- Port: `app.run(debug=True, port=5000)`
- Max file size: `MAX_CONTENT_LENGTH = 16 * 1024 * 1024`
- Upload folder: `UPLOAD_FOLDER = 'uploads'`

### OpenAI Settings

Edit `utils/resume_generator.py` to modify:
- Model: Change `model="gpt-4"` to preferred model
- Temperature: Adjust creativity (0.7 is default)
- Max tokens: Adjust response length

## Tips for Best Results

1. **Resume Content**: Include as much detail as possible in your original resume
2. **Job Description**: Use complete job postings for better matching
3. **Keywords**: Ensure your resume contains industry-specific keywords
4. **Formatting**: The AI will improve formatting automatically
5. **Review**: Always review generated resumes before submitting

## Troubleshooting

### "OPENAI_API_KEY not set" Error
- Make sure `.env` file exists in the project root
- Verify your API key is correct
- Restart the Flask application

### "Failed to extract resume" Error
- Ensure the PDF file is not corrupted
- Try a different PDF file
- If it's a scanned image, install Tesseract OCR

### "PDF upload size exceeded" Error
- The maximum file size is 16MB
- Try uploading a smaller PDF or compress the file

### Port Already in Use
- Change the port in `app.py`: `port=5001`
- Or kill the process using the port

## Security Notes

⚠️ **Important Security Practices**:
- Never commit `.env` file to version control
- Keep your OpenAI API key private
- Use environment variables for sensitive data
- Consider using Flask-Talisman for production
- Implement rate limiting for API endpoints

## Performance Optimization

For production use, consider:
- Using Gunicorn: `gunicorn -w 4 -b 0.0.0.0:5000 app.py`
- Adding caching for resume processing
- Implementing job queue for long-running tasks
- Using CDN for static assets

## Future Enhancements

🚀 Planned features:
- Batch resume generation for multiple jobs
- Interview question generation
- Resume scoring and feedback
- Multiple language support
- Email integration for direct sending
- Resume templates customization
- Analytics and tracking

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Create an issue on GitHub
- Email: support@airesumegenerator.com
- Check documentation and FAQs

## Disclaimer

This tool is designed to assist in resume writing. Always review and verify the generated content before submission. The creators are not responsible for any hiring outcomes or misuse of this tool.

---

Made with ❤️ by AI Resume Generator Team

**Version**: 1.0.0  
**Last Updated**: March 2026
