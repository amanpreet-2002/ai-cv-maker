import PyPDF2
import os

def extract_resume_from_pdf(pdf_path):
    """
    Extract text content from a PDF file

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Extracted text as string
    """
    try:
        text = ""

        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            # Extract text from all pages
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                # Handle None return (scanned PDFs may return None)
                if page_text:
                    text += page_text

        # Clean up the text
        text = text.strip()

        if not text:
            raise Exception("No text could be extracted from the PDF. It might be scanned or image-based.")

        return text

    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")
