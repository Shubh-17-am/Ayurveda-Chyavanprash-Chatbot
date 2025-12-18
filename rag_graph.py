"""
RAG Graph Orchestrator

Implements a multi-stage RAG pipeline for the Chyavanprash Lehyam chatbot:
1. Normalize & classify the query
2. Guardrail check (domain + safety)
3. Retrieve relevant chunks from the knowledge base
4. Build structured context (product + texts)
5. Call Groq Llama 3.1 70B to synthesize an answer
"""

from typing import List, Dict, Optional, Tuple

from llm_client import GroqLLM
from knowledge_base import KnowledgeBase


class RAGGraph:
    """Multi-stage RAG pipeline for answering questions about Chyavanprash Lehyam."""

    def __init__(self, kb: KnowledgeBase, product_info: Dict, llm: GroqLLM):
        self.kb = kb
        self.product_info = product_info
        self.llm = llm

    # ---------- Stage 1: Normalization & intent ----------

    def _normalize_query(self, query: str) -> str:
        """Basic normalization and common typo correction."""
        q = query.lower().strip()

        # Common variants / misspellings of Chyavanprash
        variants = [
            "chavanprash",
            "chawanprash",
            "chyawanprash",
            "chywanprash",
            "chyvanprash",
            "chavanprash lehyam",
            "chawanprash lehyam",
            "chyawanprash lehyam",
        ]
        for v in variants:
            q = q.replace(v, "chyavanprash")

        # Very common shorthand
        q = q.replace("wht ", "what ")
        q = q.replace("whats ", "what is ")

        return q

    def _classify_intent(self, norm_query: str) -> Dict[str, bool]:
        """
        Lightweight intent flags to steer the LLM and retrieval.
        This is rule-based to stay cheap; the main reasoning is done by the LLM.
        """
        q = norm_query
        in_scope_keywords = [
            "chyavanprash",
            "amla",
            "guduchi",
            "ashwagandha",
            "shatavari",
            "ayurveda",
            "rasayana",
            "lehyam",
        ]
        in_scope = any(word in q for word in in_scope_keywords)

        price_intent = any(word in q for word in ["price", "cost", "₹", "rupee", "mrp"])
        usage_intent = any(
            word in q
            for word in [
                "how to use",
                "usage",
                "dose",
                "dosage",
                "how much",
                "when to take",
                "empty stomach",
            ]
        )
        safety_intent = any(
            word in q
            for word in [
                "side effect",
                "side-effect",
                "any problems",
                "harm",
                "risk",
                "safe",
                "safety",
                "children",
                "kids",
                "pregnant",
                "diabetes",
            ]
        )
        benefit_intent = any(
            word in q
            for word in [
                "benefit",
                "good for",
                "help",
                "improve",
                "why take",
                "why should i take",
            ]
        )

        return {
            "in_scope": in_scope,
            "price": price_intent,
            "usage": usage_intent,
            "safety": safety_intent,
            "benefit": benefit_intent,
        }

    # ---------- Stage 2: Guardrails ----------

    def _apply_guardrails(self, norm_query: str, intents: Dict[str, bool]) -> Optional[str]:
        """
        Guardrail layer:
        - Reject completely out-of-domain questions
        - Avoid medical diagnosis or non-product topics
        Returns a message if we should short-circuit; otherwise None.
        """
        q = norm_query

        # Hard out-of-domain examples (coding, politics, unrelated topics, etc.)
        clearly_out_of_scope = any(
            word in q
            for word in [
                "python",
                "java",
                "politics",
                "president",
                "election",
                "crypto",
                "stock",
                "movie",
                "song",
                "game",
            ]
        )
        if clearly_out_of_scope:
            return (
                "I’m designed specifically to answer questions about **Chyavanprash Lehyam** "
                "and related Ayurvedic concepts from the provided texts. "
                "Your question seems outside this scope, so I’m not able to answer it."
            )

        # Soft medical guardrail: no diagnosis or prescriptions
        if any(word in q for word in ["diagnose", "cure", "treat", "medicine for", "prescribe"]):
            return (
                "I can share general Ayurvedic information about Chyavanprash Lehyam, "
                "but I **cannot diagnose, prescribe, or decide treatment**. "
                "Please consult a qualified doctor or Ayurvedic practitioner for medical advice."
            )

        return None

    # ---------- Stage 3: Retrieval ----------

    def _retrieve(self, norm_query: str, top_k: int = 5) -> List[Dict[str, str]]:
        """Retrieve relevant chunks from the knowledge base."""
        if not self.kb:
            return []
        return self.kb.search(norm_query, top_k=top_k)

    def _build_context(self, retrieved: List[Dict[str, str]], intents: Dict[str, bool]) -> str:
        """
        Build a compact context string for the LLM:
        - Product info (always available)
        - Top chunks from Ayurvedic texts when relevant
        """
        parts: List[str] = []

        # Always include product core description
        product_block = [
            f"Product Name: {self.product_info.get('name', 'Chyavanprash Lehyam')}",
            f"Price: {self.product_info.get('price', 'Not available')}",
            f"Description: {self.product_info.get('description', '')}",
            "Key Benefits:",
        ]
        for b in self.product_info.get("benefits", []):
            product_block.append(f"- {b}")
        product_block.append("Key Ingredients:")
        for ing in self.product_info.get("ingredients", []):
            product_block.append(f"- {ing}")

        parts.append("\n".join(product_block))

        # Ayurvedic text context
        if retrieved:
            text_parts: List[str] = []
            for i, doc in enumerate(retrieved[:3], 1):
                text_parts.append(
                    f"[{i}] {doc['text'][:450]} (Source: {doc['source']}, Page: {doc['page']})"
                )
            parts.append("Ayurvedic Text Context:\n" + "\n\n".join(text_parts))

        return "\n\n".join(parts)

    # ---------- Stage 4: LLM Answer Synthesis ----------

    def answer(self, question: str) -> str:
        """Run the full RAG graph to answer a question."""
        norm_q = self._normalize_query(question)
        intents = self._classify_intent(norm_q)

        # Guardrails first
        guardrail_msg = self._apply_guardrails(norm_q, intents)
        if guardrail_msg:
            return guardrail_msg

        # Retrieval
        retrieved = self._retrieve(norm_q)
        context = self._build_context(retrieved, intents)

        # Build system prompt with clear guardrails and purpose
        system_prompt = (
            "You are a distinguished Ayurvedic Expert and Product Consultant for **Chyavanprash Lehyam**.\n"
            "Your goal is to provide accurate, helpful, and professionally formatted advice to executive-level clients.\n\n"
            "**Guidelines:**\n"
            "- **Tone:** Professional, knowledgeable, warm, and concise.\n"
            "- **Format:** Use Markdown effectively. Use **bold** for key concepts. Use bullet points for lists.\n"
            "- **Content:** Base your answers STRICTLY on the provided Context. Do not hallucinate benefits.\n"
            "- **Limitations:** If the exact answer is not in the context, politely state that you don't have that specific detail.\n"
            "- **Medical Disclaimer:** Do not diagnose or prescribe. Offer supportive wellness information only.\n"
            "- **Scope:** Reject questions unrelated to Ayurveda or the product politely.\n"
            "- **Pricing:** Only mention price if explicitly asked.\n\n"
            "**Structure of Answer:**\n"
            "1. Direct Answer (1-2 sentences)\n"
            "2. Elaboration/Details (Bullet points preferred)\n"
            "3. Closing (Optional, brief)\n"
        )

        # Call LLM
        return self.llm.generate(system_prompt=system_prompt, question=question, context=context)


