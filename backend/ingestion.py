from pypdf import PdfReader

def extract_text_from_pdf(file_path: str) -> str:
    """PDF file se saara text extract karta hai"""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """
    Text ko chhote chunks mein todta hai.
    chunk_size = har chunk mein kitne characters honge
    overlap = do chunks ke beech kitna text common rahega (context na tootey isliye)
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap  # overlap ke saath aage badhna
    return chunks