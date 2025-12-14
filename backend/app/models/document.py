"""
Document database models
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from app.db.base import Base


class DocumentStatus(str, enum.Enum):
    """Document processing status"""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentType(str, enum.Enum):
    """Document type classification"""
    COMMERCIAL_CONTRACT = "commercial_contract"
    EMPLOYMENT_AGREEMENT = "employment_agreement"
    NDA = "non_disclosure_agreement"
    SERVICE_AGREEMENT = "service_agreement"
    LEASE_AGREEMENT = "lease_agreement"
    PARTNERSHIP_AGREEMENT = "partnership_agreement"
    TERMS_OF_SERVICE = "terms_of_service"
    PRIVACY_POLICY = "privacy_policy"
    OTHER = "other"


class Document(Base):
    """Document model"""

    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # File information
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=False)

    # Document metadata
    document_type = Column(Enum(DocumentType), nullable=True)
    language = Column(String(10), default="en", nullable=False)
    page_count = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)

    # Processing status
    status = Column(Enum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False, index=True)
    processing_started_at = Column(DateTime, nullable=True)
    processing_completed_at = Column(DateTime, nullable=True)
    processing_error = Column(Text, nullable=True)

    # Analysis results summary
    has_analysis = Column(Boolean, default=False, nullable=False)
    clause_count = Column(Integer, nullable=True)
    overall_risk_score = Column(Float, nullable=True)
    compliance_score = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    owner = relationship("User", back_populates="documents")
    analysis = relationship("Analysis", back_populates="document", uselist=False, cascade="all, delete-orphan")
    clauses = relationship("Clause", back_populates="document", cascade="all, delete-orphan")
    risks = relationship("Risk", back_populates="document", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Document {self.filename}>"


class Analysis(Base):
    """Analysis results for a document"""

    __tablename__ = "analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)

    # Document structure analysis
    document_structure = Column(JSON, nullable=True)

    # Summary
    executive_summary = Column(Text, nullable=True)
    key_points = Column(JSON, nullable=True)
    plain_language_overview = Column(Text, nullable=True)

    # Parties
    parties = Column(JSON, nullable=True)

    # Dates
    effective_date = Column(DateTime, nullable=True)
    expiration_date = Column(DateTime, nullable=True)
    critical_dates = Column(JSON, nullable=True)

    # Financial summary
    financial_summary = Column(JSON, nullable=True)

    # Compliance results
    compliance_results = Column(JSON, nullable=True)
    overall_compliance_score = Column(Float, nullable=True)

    # Risk summary
    overall_risk_score = Column(Float, nullable=True)
    risk_level = Column(String(20), nullable=True)
    risk_summary = Column(JSON, nullable=True)

    # Processing metadata
    processing_metadata = Column(JSON, nullable=True)
    model_used = Column(String(100), nullable=True)
    processing_time_seconds = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    document = relationship("Document", back_populates="analysis")

    def __repr__(self):
        return f"<Analysis for Document {self.document_id}>"
