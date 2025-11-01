def extract_text(filepath):
    if filepath.endswith('.pdf'):
        import pdfplumber
        with pdfplumber.open(filepath) as pdf:
            return '\n'.join(page.extract_text() for page in pdf.pages if page.extract_text())
    elif filepath.endswith('.docx'):
        from docx import Document
        doc = Document(filepath)
        return '\n'.join(p.text for p in doc.paragraphs)
    elif filepath.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return ""
