"""
Chatbot Module
Handles conversation and generates responses using product info and knowledge base
"""
from typing import List, Dict, Optional
import re

from llm_client import GroqLLM
from rag_graph import RAGGraph

class AyurvedaChatbot:
    def __init__(self, knowledge_base, product_info: Dict, llm: Optional[GroqLLM] = None):
        self.kb = knowledge_base
        self.product_info = product_info
        self.llm = llm
        # Multi-stage RAG graph (only if LLM is available)
        self.rag_graph: Optional[RAGGraph] = None
        if self.llm is not None and self.kb is not None:
            # Let exceptions propagate or log them efficiently
            try:
                self.rag_graph = RAGGraph(self.kb, self.product_info, self.llm)
            except Exception as e:
                print(f"Error initializing RAG Graph: {e}")
                self.rag_graph = None
    
    def generate_response(self, user_query: str) -> str:
        """Generate response based on user query and knowledge base"""
        if not user_query or not user_query.strip():
            return "Please ask me a question about Chyavanprash Lehyam. I can help with product information, benefits, ingredients, usage, and more!"
        
        # Handle greetings first (short form for chat)
        if self.is_greeting(user_query):
            return self.handle_greeting(short=True)

        # If we have a full LLM-based RAG graph, delegate to it (LLM-based GenAI bot)
        if self.rag_graph is not None:
            try:
                return self.rag_graph.answer(user_query)
            except Exception as e:
                # Log error and inform the user
                error_msg = f"LLM Error: {str(e)}"
                print(error_msg)
                return "✨ I'm currently optimizing my connection to the knowledge core. Please try again in a moment for a precision answer."

        # If RAG graph is not initialized (e.g. no LLM), we return an error state
        return "System Error: LLM is not initialized. Please check your configuration."
    
    def _generate_kb_based_answer(self, query: str) -> str:
        """Generate answer using knowledge base search + product info (no LLM required)"""
        if not self.kb:
            return (
                "I'm having trouble accessing the knowledge base. "
                "Chyavanprash Lehyam is a classical Ayurvedic formulation that supports immunity, "
                "stamina, digestion, and respiratory health."
            )
        
        # Normalize query (fix common typos)
        normalized = query.lower().strip()
        normalized = normalized.replace("chavanprash", "chyavanprash")
        normalized = normalized.replace("chawanprash", "chyavanprash")
        normalized = normalized.replace("wht ", "what ")
        
        # Search knowledge base
        try:
            relevant_docs = self.kb.search(normalized, top_k=5)
        except Exception as e:
            print(f"KB search error: {e}")
            relevant_docs = []
        
        # Build answer from product info + retrieved context
        answer_parts = []
        
        # Always include product description for "what is" questions
        if any(word in normalized for word in ["what is", "tell me about", "explain", "describe"]):
            answer_parts.append(f"**About {self.product_info['name']}:**\n\n{self.product_info['description']}")
            
            # Add key highlights
            answer_parts.append("\n**Key Highlights:**")
            answer_parts.append("• Made with wild forest Amlas, Guduchi, Ashwagandha, Shatavari, and 43+ ingredients")
            answer_parts.append("• Traditional preparation methods (Lehya Paaka Vidhi & Sneha Kalpana)")
            answer_parts.append("• Free from preservatives and refined sugar")
            answer_parts.append("• Safe for daily use by kids and adults")
            answer_parts.append("• Improves immunity, stamina, digestion, and respiratory strength")
            
            # Only add price if explicitly asked
            if any(word in normalized for word in ["price", "cost", "₹", "rupee", "how much"]):
                answer_parts.append(f"\n**Price:** {self.product_info['price']}")
        
        # Add relevant Ayurvedic context from PDFs
        if relevant_docs:
            answer_parts.append("\n**Relevant Information from Ayurvedic Texts:**")
            for i, doc in enumerate(relevant_docs[:3], 1):
                # Filter out irrelevant snippets (copyright, random text)
                text = doc['text'].strip()
                if len(text) > 50 and not text.startswith("©") and not text.startswith("All right reserved"):
                    # Only include if it seems relevant to the query
                    if any(word in text.lower() for word in ["rasayana", "rejuvenation", "ojas", "bala", "immunity", "digestion", "respiratory", "prana"]):
                        answer_parts.append(f"\n[{i}] {text[:400]}...\n(Source: {doc['source']}, Page: {doc['page']})")
        
        # If no good context found, provide basic product info
        if len(answer_parts) == 0:
            answer_parts.append(f"**{self.product_info['name']}**\n\n{self.product_info['description']}")
            answer_parts.append("\n**Key Benefits:**")
            for benefit in self.product_info['benefits']:
                answer_parts.append(f"• {benefit}")
        
        return "\n".join(answer_parts)
    
    def is_greeting(self, query: str) -> bool:
        """Check if query is a greeting"""
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'namaste']
        how_are_you = ['how are you', 'how are u', 'how do you do', 'how is it going']
        
        query_lower = query.lower().strip()
        
        # Check simple greetings
        if any(greeting in query_lower for greeting in greetings):
            if len(query.split()) <= 3:
                return True
                
        # Check "how are you" variants explicitly
        if any(phrase in query_lower for phrase in how_are_you):
            return True
            
        return False
    
    def handle_greeting(self, short: bool = False) -> str:
        """Handle greeting messages (short for chat, long for initial welcome)"""
        # If called from a user message context (short=True), we can vary the response
        if short:
            return """Namaste! I'm functioning well and ready to help you with questions about Chyavanprash.
Ask me about benefits, ingredients, usage, safety, or Ayurvedic properties."""

        return """Namaste! 👋

Welcome to the Ayurveda Chatbot for Chyavanprash Lehyam!

I can help you with:
• Product information and pricing
• Benefits and ingredients
• Ayurvedic properties and usage
• Questions about immunity, digestion, stamina, respiratory health, and more

How can I assist you today?"""

