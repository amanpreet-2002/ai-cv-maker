from flask import Flask, render_template, request, jsonify, send_file
import os
from dotenv import load_dotenv
from utils.pdf_reader import extract_resume_from_pdf
from utils.resume_generator import generate_resume
from utils.document_generator import generate_pdf, generate_docx

# Load environment variables
load_dotenv()

# Constants
MAX_INPUT_LENGTH = 15000  # Max characters for resume/job description

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """Upload and extract resume from PDF"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['resume']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are supported'}), 400

        # Save file temporarily with unique name to avoid collisions
        import uuid
        safe_filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(filepath)

        try:
            # Extract resume content
            resume_text = extract_resume_from_pdf(filepath)
        finally:
            # Always clean up temp file
            if os.path.exists(filepath):
                os.remove(filepath)

        return jsonify({
            'success': True,
            'resume_content': resume_text
        }), 200

    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500


@app.route('/api/generate-resume', methods=['POST'])
def generate_new_resume():
    """
    Generate a new resume based on job description.
    Returns JSON data for preview. Use /api/download-resume to get PDF/DOCX.
    """
    try:
        data = request.get_json()

        job_description = data.get('job_description', '')
        old_resume = data.get('old_resume', '')
        feedback = data.get('feedback', '')  # Optional feedback for regeneration

        # Validation
        if not job_description:
            return jsonify({'error': 'Job description is required'}), 400

        if not old_resume:
            return jsonify({'error': 'Resume content is required'}), 400

        # Input length validation
        if len(job_description) > MAX_INPUT_LENGTH:
            return jsonify({
                'error': f'Job description too long. Maximum {MAX_INPUT_LENGTH} characters.'
            }), 400

        if len(old_resume) > MAX_INPUT_LENGTH:
            return jsonify({
                'error': f'Resume too long. Maximum {MAX_INPUT_LENGTH} characters.'
            }), 400

        # Generate optimized resume using AI
        resume_data = generate_resume(old_resume, job_description, feedback=feedback)

        return jsonify({
            'success': True,
            'resume_data': resume_data
        }), 200

    except Exception as e:
        return jsonify({'error': f'Error generating resume: {str(e)}'}), 500


@app.route('/api/download-resume', methods=['POST'])
def download_resume():
    """
    Download resume as PDF or DOCX.
    Accepts already-generated resume_data (no new AI call needed).
    """
    try:
        data = request.get_json()

        resume_data = data.get('resume_data')
        output_format = data.get('format', 'pdf').lower()

        if not resume_data:
            return jsonify({'error': 'Resume data is required'}), 400

        if output_format not in ['pdf', 'docx']:
            return jsonify({'error': 'Format must be pdf or docx'}), 400

        # Generate document from stored data (NO AI call)
        if output_format == 'docx':
            doc_buffer = generate_docx(resume_data)
            filename = 'optimized_resume.docx'
            mimetype = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        else:
            doc_buffer = generate_pdf(resume_data)
            filename = 'optimized_resume.pdf'
            mimetype = 'application/pdf'

        doc_buffer.seek(0)

        return send_file(
            doc_buffer,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        return jsonify({'error': f'Error downloading resume: {str(e)}'}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


if __name__ == '__main__':
    # Use environment variable for debug mode, default to False for safety (production)
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', debug=debug_mode, port=port)
