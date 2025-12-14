"""
Document parsing service for PDF, DOCX, and images (OCR)
"""

import io
import logging
from typing import Dict, Any, Optional
from pathlib import Path

# PDF parsing
import PyPDF2
import pdfplumber
import fitz  # PyMuPDF

# DOCX parsing
from docx import Document as DocxDocument

# OCR
from PIL import Image
import pytesseract

# Image conversion
from pdf2image import convert_from_bytes

from app.core.config import settings
from app.core.exceptions import AppException


logger = logging.getLogger(__name__)


class ParsingService:
    """Service for parsing various document formats"""

    def __init__(self):
        """Initialize parsing service"""
        # Configure Tesseract path if specified
        if settings.TESSERACT_PATH:
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_PATH

    async def parse_document(
        self,
        file_content: bytes,
        filename: str,
        mime_type: str
    ) -> Dict[str, Any]:
        """
        Parse document and extract text

        Args:
            file_content: File content as bytes
            filename: Original filename
            mime_type: MIME type of the file

        Returns:
            Dictionary with parsed content and metadata

        Raises:
            AppException: If parsing fails
        """
        try:
            if mime_type == "application/pdf":
                return await self._parse_pdf(file_content, filename)
            elif mime_type in [
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "application/msword"
            ]:
                return await self._parse_docx(file_content, filename)
            elif mime_type.startswith("image/"):
                return await self._parse_image(file_content, filename)
            elif mime_type == "text/plain":
                return await self._parse_text(file_content, filename)
            else:
                raise AppException(
                    status_code=415,
                    error_code="UNSUPPORTED_FORMAT",
                    message=f"Unsupported file format: {mime_type}"
                )
        except AppException:
            raise
        except Exception as e:
            logger.exception(f"Error parsing document {filename}: {e}")
            raise AppException(
                status_code=500,
                error_code="PARSING_ERROR",
                message="Failed to parse document",
                details={"error": str(e)}
            )

    async def _parse_pdf(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Parse PDF document using multiple methods for robustness

        Strategy:
        1. Try pdfplumber (best for text extraction)
        2. Fallback to PyMuPDF (fast and reliable)
        3. Fallback to PyPDF2 (basic extraction)
        4. Final fallback to OCR if text extraction fails
        """
        text = ""
        page_count = 0
        metadata = {}

        try:
            # Method 1: pdfplumber (best quality)
            with pdfplumber.open(io.BytesIO(file_content)) as pdf:
                page_count = len(pdf.pages)
                pages_text = []

                for i, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        pages_text.append(f"[Page {i}]\n{page_text}\n")

                text = "\n".join(pages_text)

                # Extract metadata
                if pdf.metadata:
                    metadata = {
                        "title": pdf.metadata.get("Title"),
                        "author": pdf.metadata.get("Author"),
                        "creator": pdf.metadata.get("Creator"),
                        "producer": pdf.metadata.get("Producer"),
                        "creation_date": pdf.metadata.get("CreationDate"),
                    }

        except Exception as e:
            logger.warning(f"pdfplumber failed for {filename}, trying PyMuPDF: {e}")

            try:
                # Method 2: PyMuPDF fallback
                doc = fitz.open(stream=file_content, filetype="pdf")
                page_count = len(doc)
                pages_text = []

                for i, page in enumerate(doc, 1):
                    page_text = page.get_text()
                    if page_text.strip():
                        pages_text.append(f"[Page {i}]\n{page_text}\n")

                text = "\n".join(pages_text)
                doc.close()

            except Exception as e2:
                logger.warning(f"PyMuPDF failed for {filename}, trying PyPDF2: {e2}")

                try:
                    # Method 3: PyPDF2 fallback
                    pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
                    page_count = len(pdf_reader.pages)
                    pages_text = []

                    for i, page in enumerate(pdf_reader.pages, 1):
                        page_text = page.extract_text()
                        if page_text.strip():
                            pages_text.append(f"[Page {i}]\n{page_text}\n")

                    text = "\n".join(pages_text)

                except Exception as e3:
                    logger.error(f"All PDF parsing methods failed for {filename}: {e3}")

        # If no text extracted or very little text, try OCR
        if not text or len(text.strip()) < 100:
            logger.info(f"Text extraction yielded little content, attempting OCR for {filename}")
            try:
                text = await self._ocr_pdf(file_content)
                page_count = text.count("[Page ")  # Approximate page count
            except Exception as e:
                logger.error(f"OCR failed for {filename}: {e}")
                raise AppException(
                    status_code=500,
                    error_code="OCR_FAILED",
                    message="Failed to extract text from PDF using OCR"
                )

        # Calculate word count
        word_count = len(text.split())

        return {
            "text": text,
            "page_count": page_count,
            "word_count": word_count,
            "metadata": metadata,
            "parsing_method": "text_extraction"
        }

    async def _parse_docx(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Parse DOCX document"""
        try:
            doc = DocxDocument(io.BytesIO(file_content))

            # Extract text from paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)

            # Extract text from tables
            table_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        table_text.append(row_text)

            # Combine all text
            text = "\n\n".join(paragraphs)
            if table_text:
                text += "\n\n[TABLES]\n" + "\n".join(table_text)

            # Calculate metrics
            word_count = len(text.split())
            page_count = max(1, len(paragraphs) // 25)  # Rough estimate

            # Extract core properties
            metadata = {}
            if hasattr(doc, 'core_properties'):
                props = doc.core_properties
                metadata = {
                    "title": props.title,
                    "author": props.author,
                    "created": str(props.created) if props.created else None,
                    "modified": str(props.modified) if props.modified else None,
                }

            return {
                "text": text,
                "page_count": page_count,
                "word_count": word_count,
                "metadata": metadata,
                "parsing_method": "docx_extraction"
            }

        except Exception as e:
            logger.exception(f"Error parsing DOCX {filename}: {e}")
            raise AppException(
                status_code=500,
                error_code="DOCX_PARSING_ERROR",
                message="Failed to parse DOCX document"
            )

    async def _parse_image(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Parse image using OCR"""
        try:
            image = Image.open(io.BytesIO(file_content))

            # Perform OCR
            text = pytesseract.image_to_string(image)

            word_count = len(text.split())

            return {
                "text": text,
                "page_count": 1,
                "word_count": word_count,
                "metadata": {
                    "width": image.width,
                    "height": image.height,
                    "format": image.format,
                },
                "parsing_method": "ocr"
            }

        except Exception as e:
            logger.exception(f"Error parsing image {filename}: {e}")
            raise AppException(
                status_code=500,
                error_code="OCR_ERROR",
                message="Failed to perform OCR on image"
            )

    async def _parse_text(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Parse plain text file"""
        try:
            # Try UTF-8 first, fallback to latin-1
            try:
                text = file_content.decode("utf-8")
            except UnicodeDecodeError:
                text = file_content.decode("latin-1")

            word_count = len(text.split())
            page_count = max(1, word_count // 250)  # Rough estimate

            return {
                "text": text,
                "page_count": page_count,
                "word_count": word_count,
                "metadata": {},
                "parsing_method": "text"
            }

        except Exception as e:
            logger.exception(f"Error parsing text file {filename}: {e}")
            raise AppException(
                status_code=500,
                error_code="TEXT_PARSING_ERROR",
                message="Failed to parse text file"
            )

    async def _ocr_pdf(self, file_content: bytes) -> str:
        """
        Perform OCR on PDF by converting pages to images

        Args:
            file_content: PDF file content as bytes

        Returns:
            Extracted text from all pages
        """
        # Convert PDF pages to images
        images = convert_from_bytes(file_content)

        pages_text = []
        for i, image in enumerate(images, 1):
            # Perform OCR on each page
            page_text = pytesseract.image_to_string(image)
            if page_text.strip():
                pages_text.append(f"[Page {i}]\n{page_text}\n")

        return "\n".join(pages_text)


# Singleton instance
parsing_service = ParsingService()
