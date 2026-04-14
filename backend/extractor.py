import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp", ".gif", ".webp"}


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Extract text from a PDF or image file.

    Args:
        file_bytes: Raw file content.
        filename: Original filename used to determine file type.

    Returns:
        Extracted text as a plain string.

    Raises:
        ValueError: If the file type is unsupported or no text could be extracted.
    """
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if suffix == ".pdf":
        return _extract_from_pdf(file_bytes)
    elif suffix in SUPPORTED_IMAGE_EXTENSIONS:
        return _extract_from_image(file_bytes)
    else:
        raise ValueError(
            f"Unsupported file type '{suffix}'. "
            f"Accepted formats: PDF, {', '.join(sorted(SUPPORTED_IMAGE_EXTENSIONS))}"
        )


def _extract_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF using PyMuPDF."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = []

    for page_num, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        if text:
            pages.append(f"[Page {page_num}]\n{text}")

    doc.close()

    if not pages:
        raise ValueError(
            "No text could be extracted from this PDF. "
            "The file may be image-based — try uploading a scanned image instead."
        )

    return "\n\n".join(pages)


def _extract_from_image(file_bytes: bytes) -> str:
    """Extract text from an image using Tesseract OCR."""
    image = Image.open(io.BytesIO(file_bytes))

    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")

    text = pytesseract.image_to_string(image, lang="eng").strip()

    if not text:
        raise ValueError(
            "No text could be extracted from this image. "
            "Ensure the image is clear and contains readable text."
        )

    return text
