import docx
import io

def parse_docx_bytes(file_bytes: bytes,filenmame: str):
    """
    Parses .docx files extracting text and simple tables.
    """
    doc = docx.Document(io.BytesIO(file_bytes))
    full_text = []

    for para in doc.paragraphs:
        if para.text.strip():  # Only add non-empty paragraphs
            full_text.append(para.text.strip())

    return "\n\n".join(full_text), {"filename": filenmame, "type": "docx"}
