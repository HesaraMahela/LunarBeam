import fitz

def validate_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        num_pages = len(doc)
        doc.close()
        return num_pages
    except Exception as e:
        raise ValueError(f"Cannot open PDF: {e}")
