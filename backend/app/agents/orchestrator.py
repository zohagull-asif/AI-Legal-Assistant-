"""
Agent Orchestrator using CrewAI
Coordinates multiple AI agents for document analysis
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from crewai import Agent, Task, Crew, Process
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

from app.core.config import settings
from app.agents.prompts import (
    document_reader as doc_reader_prompts,
    clause_extractor as clause_prompts,
    risk_scorer as risk_prompts,
    summarizer as summary_prompts,
)


logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates multiple AI agents for legal document analysis
    Uses CrewAI for agent coordination
    """

    def __init__(self):
        """Initialize orchestrator with LLM configuration"""
        # Initialize primary LLM
        if settings.PRIMARY_LLM_PROVIDER == "anthropic":
            self.primary_llm = ChatAnthropic(
                model=settings.PRIMARY_MODEL,
                api_key=settings.ANTHROPIC_API_KEY,
                temperature=0,
            )
        else:
            self.primary_llm = ChatOpenAI(
                model=settings.PRIMARY_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=0,
            )

        # Create agents
        self._create_agents()

    def _create_agents(self):
        """Create all AI agents"""

        # Agent 1: Document Reader
        self.document_reader_agent = Agent(
            role="Legal Document Analyst",
            goal="Analyze document structure, identify document type, extract metadata, and create comprehensive document outline",
            backstory="""You are an expert legal document analyst with 20 years of experience
            reviewing contracts and legal documents. You excel at quickly understanding document
            structure, identifying key sections, and extracting critical metadata. You have a keen
            eye for detail and can spot unusual patterns or missing elements.""",
            llm=self.primary_llm,
            verbose=True,
            allow_delegation=False,
        )

        # Agent 2: Clause Extractor
        self.clause_extractor_agent = Agent(
            role="Legal Clause Extraction Specialist",
            goal="Extract and categorize all legal clauses from documents with precise classification and detailed analysis",
            backstory="""You are a specialized legal analyst with expertise in contract clause
            identification and classification. You can identify payment terms, liability clauses,
            termination conditions, and all other legal provisions with exceptional accuracy. You
            understand the nuances of legal language and can extract key terms and obligations.""",
            llm=self.primary_llm,
            verbose=True,
            allow_delegation=False,
        )

        # Agent 3: Risk Scorer
        self.risk_scorer_agent = Agent(
            role="Legal Risk Assessment Expert",
            goal="Identify legal risks, assess severity, and provide actionable mitigation recommendations",
            backstory="""You are a senior legal risk analyst who has reviewed thousands of contracts
            for Fortune 500 companies. You excel at identifying problematic clauses, unfavorable terms,
            and potential liabilities. You provide practical, business-focused risk assessments and
            clear recommendations for mitigation.""",
            llm=self.primary_llm,
            verbose=True,
            allow_delegation=False,
        )

        # Agent 4: Summarizer
        self.summarizer_agent = Agent(
            role="Legal Document Summarization Expert",
            goal="Create clear, concise summaries that business stakeholders can understand and act upon",
            backstory="""You are a legal communication specialist who excels at translating complex
            legal documents into plain language. You create executive summaries that capture the
            essence of agreements while highlighting the most critical points. You understand both
            legal precision and business clarity.""",
            llm=self.primary_llm,
            verbose=True,
            allow_delegation=False,
        )

    async def analyze_document(
        self,
        document_id: str,
        document_text: str,
        document_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run complete document analysis workflow

        Args:
            document_id: Unique document identifier
            document_text: Full text of the document
            document_metadata: Metadata (filename, page_count, etc.)

        Returns:
            Complete analysis results from all agents
        """
        logger.info(f"Starting analysis for document {document_id}")
        start_time = datetime.utcnow()

        try:
            # Task 1: Document Structure Analysis
            doc_analysis_task = Task(
                description=f"""Analyze the following legal document and extract comprehensive structural information.

Document Metadata:
- Filename: {document_metadata.get('filename')}
- Page Count: {document_metadata.get('page_count')}
- Word Count: {document_metadata.get('word_count')}

Document Text:
{document_text[:10000]}  # First 10k chars for context

{doc_reader_prompts.DOCUMENT_READER_INSTRUCTIONS}

Provide your analysis in valid JSON format with:
- document_type
- structure (sections, subsections)
- parties involved
- key dates
- complexity assessment
""",
                agent=self.document_reader_agent,
                expected_output="JSON object with document structure analysis"
            )

            # Task 2: Clause Extraction (depends on Task 1)
            clause_extraction_task = Task(
                description=f"""Extract and categorize all legal clauses from the document.

Document Text:
{document_text}

{clause_prompts.CLAUSE_EXTRACTION_INSTRUCTIONS}

For each clause provide:
- clause_id
- category
- text (verbatim)
- location (section, page)
- importance level
- key terms
- obligations

Return a JSON array of clause objects.
""",
                agent=self.clause_extractor_agent,
                expected_output="JSON array of extracted clauses",
                context=[doc_analysis_task]  # Depends on document analysis
            )

            # Task 3: Risk Assessment (parallel with summarization)
            risk_assessment_task = Task(
                description=f"""Analyze the document for legal risks and provide detailed risk assessment.

Document Text:
{document_text}

{risk_prompts.RISK_ASSESSMENT_INSTRUCTIONS}

Identify:
- Financial risks
- Legal/liability risks
- Operational risks
- Compliance risks

For each risk provide:
- severity (critical/high/medium/low)
- category
- description
- recommendations

Return JSON with overall risk score and array of risks.
""",
                agent=self.risk_scorer_agent,
                expected_output="JSON object with risk assessment",
                context=[doc_analysis_task, clause_extraction_task]
            )

            # Task 4: Summarization (parallel with risk assessment)
            summarization_task = Task(
                description=f"""Create a comprehensive yet concise summary of the document.

Document Type: {document_metadata.get('document_type', 'Unknown')}

{summary_prompts.SUMMARIZATION_INSTRUCTIONS}

Provide:
- Executive summary (3-5 sentences)
- Key points (5-10 bullets)
- Party obligations
- Critical dates
- Financial summary
- Plain language overview

Return JSON object with all summary components.
""",
                agent=self.summarizer_agent,
                expected_output="JSON object with document summary",
                context=[doc_analysis_task, clause_extraction_task]
            )

            # Create crew and execute
            crew = Crew(
                agents=[
                    self.document_reader_agent,
                    self.clause_extractor_agent,
                    self.risk_scorer_agent,
                    self.summarizer_agent
                ],
                tasks=[
                    doc_analysis_task,
                    clause_extraction_task,
                    risk_assessment_task,
                    summarization_task
                ],
                process=Process.sequential,  # Sequential for dependencies
                verbose=True
            )

            # Execute workflow
            result = crew.kickoff()

            # Calculate processing time
            processing_time = (datetime.utcnow() - start_time).total_seconds()

            logger.info(f"Analysis complete for document {document_id} in {processing_time}s")

            # Aggregate results
            analysis_result = {
                "document_id": document_id,
                "status": "completed",
                "document_analysis": self._parse_agent_output(doc_analysis_task.output),
                "clauses": self._parse_agent_output(clause_extraction_task.output),
                "risks": self._parse_agent_output(risk_assessment_task.output),
                "summary": self._parse_agent_output(summarization_task.output),
                "processing_metadata": {
                    "model": settings.PRIMARY_MODEL,
                    "processing_time_seconds": processing_time,
                    "completed_at": datetime.utcnow().isoformat()
                }
            }

            return analysis_result

        except Exception as e:
            logger.exception(f"Error during document analysis: {e}")
            raise

    def _parse_agent_output(self, output: Any) -> Dict[str, Any]:
        """
        Parse agent output (which might be string or dict)

        Args:
            output: Agent task output

        Returns:
            Parsed dictionary
        """
        if isinstance(output, dict):
            return output

        if isinstance(output, str):
            # Try to parse as JSON
            import json
            try:
                return json.loads(output)
            except json.JSONDecodeError:
                # Return as text if not valid JSON
                return {"raw_output": output}

        return {"output": str(output)}


# Singleton instance
orchestrator = AgentOrchestrator()
