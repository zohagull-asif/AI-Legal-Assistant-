"""
Document management API endpoints
"""

import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.core.security import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.models.document import Document, DocumentStatus
from app.schemas.document import (
    DocumentUploadResponse,
    DocumentResponse,
    DocumentListResponse,
    PaginationParams
)
from app.services.document_service import document_service
from app.core.config import settings


logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    file: UploadFile = File(..., description="Document file to upload (PDF, DOCX, or image)"),
    extract_clauses: bool = Query(default=True, description="Extract legal clauses"),
    risk_analysis: bool = Query(default=True, description="Perform risk analysis"),
    compliance_check: bool = Query(default=False, description="Check regulatory compliance"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a legal document for analysis

    **Supported formats:**
    - PDF (.pdf)
    - Microsoft Word (.docx, .doc)
    - Plain text (.txt)
    - Images (.png, .jpg, .jpeg) - OCR will be applied

    **File size limit:** 50MB

    **Returns:**
    - Document ID
    - Job ID for tracking processing status
    - Estimated completion time
    """

    # Validate file size
    if file.size and file.size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum limit of {settings.MAX_FILE_SIZE_MB}MB"
        )

    # Validate file extension
    file_extension = None
    if file.filename:
        file_extension = "." + file.filename.split(".")[-1].lower()
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"File type '{file_extension}' is not supported. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

    # Read file content
    file_content = await file.read()

    # Process upload
    try:
        result = await document_service.upload_and_process(
            user_id=current_user.id,
            filename=file.filename,
            file_content=file_content,
            mime_type=file.content_type,
            analysis_options={
                "extract_clauses": extract_clauses,
                "risk_analysis": risk_analysis,
                "compliance_check": compliance_check,
            },
            db=db
        )

        return result

    except Exception as e:
        logger.exception(f"Error uploading document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process document upload"
        )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(default=1, ge=1, description="Page number"),
    limit: int = Query(default=20, ge=1, le=100, description="Items per page"),
    status_filter: Optional[DocumentStatus] = Query(default=None, description="Filter by status"),
    sort_by: str = Query(default="created_at", description="Sort field"),
    order: str = Query(default="desc", description="Sort order (asc/desc)"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get list of user's documents

    **Query Parameters:**
    - page: Page number (default: 1)
    - limit: Items per page (default: 20, max: 100)
    - status_filter: Filter by document status
    - sort_by: Sort field (created_at, filename, status)
    - order: Sort order (asc, desc)

    **Returns:**
    - List of documents with metadata
    - Pagination information
    """

    # Build query
    query = select(Document).where(Document.user_id == current_user.id)

    # Apply status filter
    if status_filter:
        query = query.where(Document.status == status_filter)

    # Apply sorting
    if sort_by == "created_at":
        sort_column = Document.created_at
    elif sort_by == "filename":
        sort_column = Document.filename
    elif sort_by == "status":
        sort_column = Document.status
    else:
        sort_column = Document.created_at

    if order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Count total items
    count_query = select(func.count()).select_from(Document).where(Document.user_id == current_user.id)
    if status_filter:
        count_query = count_query.where(Document.status == status_filter)

    total_result = await db.execute(count_query)
    total_items = total_result.scalar()

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    # Execute query
    result = await db.execute(query)
    documents = result.scalars().all()

    # Calculate pagination
    total_pages = (total_items + limit - 1) // limit

    return {
        "documents": [
            {
                "document_id": str(doc.id),
                "filename": doc.filename,
                "status": doc.status,
                "uploaded_at": doc.created_at,
                "file_size_bytes": doc.file_size_bytes,
                "page_count": doc.page_count,
                "has_analysis": doc.has_analysis,
                "risk_score": doc.overall_risk_score,
            }
            for doc in documents
        ],
        "pagination": {
            "page": page,
            "limit": limit,
            "total_items": total_items,
            "total_pages": total_pages,
        }
    }


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get document details by ID

    **Returns:**
    - Complete document information
    - Processing status
    - Metadata
    """

    # Get document
    result = await db.execute(
        select(Document).where(
            and_(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a document and all associated data

    **Note:** This action cannot be undone.
    """

    # Get document
    result = await db.execute(
        select(Document).where(
            and_(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Delete from storage
    try:
        await document_service.delete_file(document.file_path)
    except Exception as e:
        logger.warning(f"Failed to delete file {document.file_path}: {e}")

    # Delete from database (cascades to related records)
    await db.delete(document)
    await db.commit()

    return None


@router.get("/{document_id}/analysis")
async def get_document_analysis(
    document_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get complete analysis results for a document

    **Returns:**
    - Document structure analysis
    - Extracted clauses
    - Risk assessment
    - Summary
    - Compliance results (if applicable)
    """

    # Verify document ownership
    result = await db.execute(
        select(Document).where(
            and_(
                Document.id == document_id,
                Document.user_id == current_user.id
            )
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    if not document.has_analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not available for this document"
        )

    # Get analysis results
    analysis = await document_service.get_analysis(document_id, db)

    return analysis
