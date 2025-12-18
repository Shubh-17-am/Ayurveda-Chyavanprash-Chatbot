
from rag_graph import RAGGraph
from chatbot import AyurvedaChatbot

# Mock objects
class MockLLM:
    def generate(self, system_prompt, question, context):
        return "LLM Response Placeholder"

product_info = {
    'name': 'Chyavanprash',
    'description': 'A herbal jam.',
    'benefits': ['Immunity'],
    'ingredients': ['Amla']
}

# Test RAGGraph Guardrails
print("--- Testing RAGGraph Guardrails ---")
rag = RAGGraph(kb=None, product_info=product_info, llm=MockLLM())

queries = [
    "What is Chyavanprash?",  # Should be in scope
    "How long does it take to see results?", # Currently fails?
    "how are u", # Currently fails?
    "Write a python script", # Should be out of scope
]

for q in queries:
    norm = rag._normalize_query(q)
    intents = rag._classify_intent(norm)
    guardrail_msg = rag._apply_guardrails(norm, intents)
    print(f"Query: '{q}'")
    print(f"  Normalized: '{norm}'")
    print(f"  Intents: {intents}")
    print(f"  Guardrail Rejected: {guardrail_msg is not None}")
    if guardrail_msg:
        print(f"  Message: {guardrail_msg[:50]}...")
    print("-" * 20)

# Test Chatbot Greeting
print("\n--- Testing Chatbot Greetings ---")
chatbot = AyurvedaChatbot(knowledge_base=None, product_info=product_info, llm=MockLLM())
greetings = ["hello", "how are u", "hi", "good morning"]
for g in greetings:
    is_g = chatbot.is_greeting(g)
    print(f"Greeting '{g}': {is_g}")
