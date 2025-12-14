"""
Risk database model
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from app.db.base import Base


class RiskSeverity(str, enum.Enum):
    """Risk severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RiskCategory(str, enum.Enum):
    """Risk category classification"""
    FINANCIAL_LIABILITY = "financial_liability"
    TERMINATION_RIGHTS = "termination_rights"
    DATA_PRIVACY = "data_privacy"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    REGULATORY_COMPLIANCE = "regulatory_compliance"
    OPERATIONAL_CONSTRAINTS = "operational_constraints"
    LEGAL_LIABILITY = "legal_liability"
    REPUTATIONAL = "reputational"
    OTHER = "other"


class Risk(Base):
    """Risk model for storing identified legal risks"""

    __tablename__ = "risks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)

    # Risk identification
    risk_id = Column(String(50), nullable=False)  # e.g., "risk_001"

    # Classification
    severity = Column(Enum(RiskSeverity), nullable=False, index=True)
    category = Column(Enum(RiskCategory), nullable=False, index=True)
    score = Column(Float, nullable=False)  # 0-10 scale

    # Description
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)

    # Associated clause
    affected_clause_id = Column(String(50), nullable=True)
    clause_text = Column(Text, nullable=True)
    location = Column(String(100), nullable=True)

    # Impact analysis
    impact_analysis = Column(JSON, nullable=True)
    red_flags = Column(JSON, nullable=True)

    # Recommendations
    recommendations = Column(JSON, nullable=True)
    industry_benchmark = Column(Text, nullable=True)

    # Metadata
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    document = relationship("Document", back_populates="risks")

    def __repr__(self):
        return f"<Risk {self.risk_id} - {self.severity} - {self.category}>"
