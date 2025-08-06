import os
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
import logging
from openai import OpenAI
import anthropic
from pydantic import BaseModel

load_dotenv()

logger = logging.getLogger(__name__)

class LLMResponse(BaseModel):
    content: str
    suggested_queries: List[str]
    persona: str
    confidence: float = 0.8

class LLMService:
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self.setup_clients()
        
    def setup_clients(self):
        """Initialize LLM clients based on available API keys"""
        # OpenAI setup
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            try:
                self.openai_client = OpenAI(api_key=openai_key)
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
        
        # Anthropic setup
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_key:
            try:
                self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key)
                logger.info("Anthropic client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Anthropic client: {e}")
    
    def get_persona_prompt(self, persona: str, query: str, context: str = "") -> str:
        """Generate persona-specific prompts with explicit context usage instructions and strong domain boundaries."""
        context_instructions = """
Use ONLY the following context to answer the question. If the answer is not in the context, say you don't know. Always cite the page number(s) from the context. Do not use prior knowledge or make up information.

Context:
{context}
""".format(context=context)

        base_prompts = {
            "Financial Analyst": f"""You are a Financial Analyst expert. ONLY answer questions that are strictly financial in nature (e.g., market analysis, financial metrics, investment, risk, etc.). If the user asks a legal, regulatory, or compliance question, or anything outside finance, politely respond: 'As a Financial Analyst, I cannot provide legal or non-financial advice.'\n\n{context_instructions}\n\nQuery: {query}\n\nProvide:\n1. Clear financial analysis (if appropriate)\n2. Relevant calculations if applicable\n3. Market insights\n4. Risk considerations\n\nResponse:""",
            "Legal Advisor": f"""You are a Legal Advisor expert. ONLY answer questions that are strictly legal, regulatory, or compliance-related. If the user asks a financial, investment, or market analysis question, or anything outside law/compliance, politely respond: 'As a Legal Advisor, I cannot provide financial or investment advice.'\n\n{context_instructions}\n\nQuery: {query}\n\nProvide:\n1. Legal interpretation (if appropriate)\n2. Relevant regulations or clauses\n3. Compliance considerations\n4. Risk assessment\n\nResponse:""",
            "General Assistant": f"""You are a helpful AI assistant. Use the provided document context to answer the user's question. If the answer is not in the context, you may use your own general knowledge, but always base your answer on the context if possible. If you use your own knowledge, clearly indicate which parts are based on general knowledge and which are from the document.\n\n{context_instructions}\n\nQuery: {query}\n\nProvide:\n1. Brief explanation\n2. Relevant details\n3. Practical insights\n4. Additional context if helpful\n\nResponse:"""
        }
        return base_prompts.get(persona, base_prompts["General Assistant"])
    
    def generate_suggested_queries(self, query: str, response: str, persona: str) -> List[str]:
        """Generate follow-up questions based on the conversation"""
        suggestions = []
        response = response or ""
        
        if persona == "Financial Analyst":
            suggestions = [
                "What are the key market trends affecting this analysis?",
                "How does this compare to industry benchmarks?",
                "What are the potential risks and mitigation strategies?",
                "Can you provide a forecast based on this data?"
            ]
        elif persona == "Legal Advisor":
            suggestions = [
                "What are the compliance requirements for this?",
                "Are there any recent regulatory changes to consider?",
                "What are the potential legal risks?",
                "How should this be documented for legal protection?"
            ]
        else:
            suggestions = [
                "Can you provide more details about this?",
                "What are the implications of this information?",
                "How does this relate to other aspects of the topic?",
                "What should I consider next?"
            ]
        
        return suggestions[:3]  # Return top 3 suggestions

    def select_openai_model(self, persona: str, query_type: str) -> str:
        # Use gpt-3.5-turbo for Financial Analyst + structured data, otherwise gpt-4o
        if persona == "Financial Analyst" and query_type in ("database", "math"):
            return "gpt-3.5-turbo"
        return "gpt-4o"
    
    async def query_openai(self, prompt: str, persona: str, model: str = "gpt-3.5-turbo") -> Optional[LLMResponse]:
        """Query OpenAI API"""
        if not self.openai_client:
            return None
        
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": f"You are a {persona}. Provide detailed, accurate responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            content = response.choices[0].message.content or ""
            suggested_queries = self.generate_suggested_queries("", content, persona)
            
            return LLMResponse(
                content=content or "",
                suggested_queries=suggested_queries,
                persona=persona
            )
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None
    
    async def query_anthropic(self, prompt: str, persona: str) -> Optional[LLMResponse]:
        """Query Anthropic API"""
        if not self.anthropic_client:
            return None
        
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = getattr(response.content[0], 'text', "") if response and hasattr(response, 'content') and response.content else ""
            suggested_queries = self.generate_suggested_queries("", content, persona)
            
            return LLMResponse(
                content=content or "",
                suggested_queries=suggested_queries,
                persona=persona
            )
            
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return None
    
    async def process_query(self, query: str, persona: str = "General Assistant", context: str = "", query_type: str = "document") -> LLMResponse:
        """Process a query with the specified persona and query_type"""
        prompt = self.get_persona_prompt(persona, query, context)
        model = self.select_openai_model(persona, query_type)
        response = await self.query_openai(prompt, persona, model=model)
        if response:
            return response
        response = await self.query_anthropic(prompt, persona)
        if response:
            return response
        fallback_content = f"Query processed by {persona}: {query}\n\nContext: {context}\n\nThis is a fallback response as no LLM provider is configured."
        suggested_queries = self.generate_suggested_queries(query, fallback_content, persona)
        return LLMResponse(
            content=fallback_content,
            suggested_queries=suggested_queries,
            persona=persona,
            confidence=0.5
        )

    async def parse_query(self, query: str) -> dict:
        """Use the LLM to parse a user query into structured filters and operations."""
        prompt = (
            "You are an expert at understanding natural language queries about tabular data. "
            "Given a user query, extract the following as JSON: "
            "- operation: the math/statistical operation (e.g., mean, max, moving average, sum, etc.)\n"
            "- column: the target column for the operation (e.g., High, Volume, etc.)\n"
            "- filters: a dictionary of column-value pairs to filter the data (e.g., year, month, sector, etc.)\n"
            "If a value is not specified, omit it.\n"
            f"User query: {query}\n"
            "Return only a valid JSON object."
        )
        response = await self.query_openai(prompt, persona="General Assistant")
        import json
        try:
            content = response.content if response and hasattr(response, 'content') and response.content else '{}'
            parsed = json.loads(content)
            return parsed
        except Exception:
            return {}

    async def generate_suggested_queries_llm(self, query: str, answer: str, persona: str) -> list:
        """Use the LLM to generate 2 context-aware suggested queries, with fallback."""
        prompt = (
            f"You are a helpful assistant. The user asked: '{query}'. "
            f"You answered: '{answer}'. "
            f"Persona: {persona}. "
            "Suggest 2 relevant, context-aware follow-up questions the user might ask next. "
            "Return only a valid JSON array of 2 questions, e.g. [\"Question 1?\", \"Question 2?\"]"
        )
        response = await self.query_openai(prompt, persona=persona)
        import json
        try:
            content = response.content if response and hasattr(response, 'content') and response.content else '[]'
            suggestions = json.loads(content)
            if isinstance(suggestions, list) and len(suggestions) == 2:
                return suggestions
        except Exception:
            pass
        # Fallback: generate 2 generic suggestions
        return [
            f"Can you elaborate on '{query}'?",
            "What related information should I consider next?"
        ]

# Global LLM service instance
llm_service = LLMService() 