"""
Clause database model
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from app.db.base import Base


class ClauseCategory(str, enum.Enum):
    """Clause category classification"""
    PAYMENT_TERMS = "payment_terms"
    TERMINATION = "termination_conditions"
    LIABILITY = "liability_limitations"
    CONFIDENTIALITY = "confidentiality_obligations"
    INTELLECTUAL_PROPERTY = "intellectual_property_rights"
    WARRANTIES = "warranties_representations"
    INDEMNIFICATION = "indemnification"
    DISPUTE_RESOLUTION = "dispute_resolution"
    FORCE_MAJEURE = "force_majeure"
    AMENDMENT = "amendment_procedures"
    NOTICE = "notice_requirements"
    GOVERNING_LAW = "governing_law"
    ASSIGNMENT = "assignment_restrictions"
    OTHER = "other"


class ClauseImportance(str, enum.Enum):
    """Clause importance level"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Clause(Base):
    """Clause model for storing extracted legal clauses"""

    __tablename__ = "clauses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)

    # Clause identification
    clause_id = Column(String(50), nullable=False)  # e.g., "clause_001"

    # Classification
    category = Column(Enum(ClauseCategory), nullable=False, index=True)
    subcategory = Column(String(100), nullable=True)
    title = Column(String(255), nullable=True)

    # Content
    text = Column(Text, nullable=False)
    context = Column(Text, nullable=True)

    # Location
    section = Column(String(50), nullable=True)
    page = Column(Integer, nullable=True)
    paragraph = Column(Integer, nullable=True)
    start_char = Column(Integer, nullable=True)
    end_char = Column(Integer, nullable=True)

    # Analysis
    importance = Column(Enum(ClauseImportance), nullable=False, index=True)
    key_terms = Column(JSON, nullable=True)
    obligations = Column(JSON, nullable=True)
    related_clause_ids = Column(JSON, nullable=True)

    # Metadata
    extraction_confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    document = relationship("Document", back_populates="clauses")

    def __repr__(self):
        return f"<Clause {self.clause_id} - {self.category}>"
