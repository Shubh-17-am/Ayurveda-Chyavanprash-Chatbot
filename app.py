"""
Streamlit App for Ayurveda Chatbot
Main application file
"""
import os
# Fix for HuggingFace tokenizers parallelism warning in Streamlit
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from pdf_processor import PDFProcessor
from knowledge_base import KnowledgeBase
from chatbot import AyurvedaChatbot
from llm_client import GroqLLM

# Product Information
PRODUCT_INFO = {
    'name': 'Chyavanprash Lehyam',
    'price': 'Sale price M.R.P. ₹369, Regular price ₹410 (10% OFF)',
    'description': 'Kerala Ayurveda Chyavanprash is a classical Ayurvedic formulation made using wild forest Amlas, Guduchi, Ashwagandha, Shatavari, and over 43 other potent ingredients. Following the traditional Lehya Paaka Vidhi and Sneha Kalpana methods, it is slow-cooked for maximum absorption and efficacy. Free from refined sugar, additives, and preservatives, it is crafted in small batches using seasonal, native-sourced ingredients. Ideal for daily use by kids and adults, it improves immunity, stamina, digestion, and respiratory strength naturally.',
    'benefits': [
        'Daily immune support with Amla.',
        'Improves stamina, digestion & vitality.',
        'Safe for kids and adults, year-round.',
        'No preservatives, refined sugar-free.',
        'Rejuvenates and revitalizes the body.'
    ],
    'ingredients': [
        'Wild Forest Amla: Rich in natural Vitamin C, supports immunity and rejuvenation.',
        'Guduchi: Enhances immunity and acts as a natural detoxifier.',
        'Ashwagandha: Revitalizes energy, reduces stress, and supports overall vitality.',
        'Shatavari: Supports digestion, hormonal balance, and respiratory health.',
        'Jaggery: Natural Sweetener aids digestion and ingredient absorption.'
    ]
}

# PDF file paths
PDF_FILES = [
    'Astanga-hrdayam RH Singh.pdf',
    'Charaka Samhita Text with English Tanslation - P.V. Sharma_text.pdf'
]

@st.cache_resource
def initialize_knowledge_base():
    """Initialize and load knowledge base (cached for performance)"""
    kb_file = 'knowledge_base.pkl'
    
    kb = KnowledgeBase()
    
    # Check if knowledge base already exists
    if os.path.exists(kb_file) and os.path.exists('knowledge_base.index'):
        try:
            kb.load(kb_file)
            st.success("Knowledge base loaded successfully!")
            return kb
        except Exception as e:
            st.warning(f"Error loading knowledge base: {e}. Rebuilding...")
    
    # Build knowledge base from PDFs
    st.info("Building knowledge base from PDFs. This may take a few minutes...")
    
    # Process PDFs
    processor = PDFProcessor([os.path.join('.', pdf) for pdf in PDF_FILES])
    documents = processor.process_all_pdfs()
    
    if not documents:
        st.error("No documents found. Please check if PDF files exist.")
        return None
    
    # Create embeddings
    kb.create_embeddings(documents)
    
    # Save for future use
    try:
        kb.save(kb_file)
        st.success("Knowledge base created and saved!")
    except Exception as e:
        st.warning(f"Could not save knowledge base: {e}")
    
    return kb

def main():
    st.set_page_config(
        page_title="Ayurveda Chatbot - Chyavanprash",
        page_icon="🌿",
        layout="wide"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    /* Premium Font */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Lato:wght@400;700&display=swap');

    /* Global Styles */
    .stApp {
        background-color: #fdfdfd;
        font-family: 'Lato', sans-serif;
        color: #333333; /* Force dark text to override Dark Mode defaults */
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Header Styling */
    .main-header {
        font-family: 'Playfair Display', serif;
        font-size: 3rem;
        color: #2d5016 !important; /* Force green color */
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    .sub-header {
        font-family: 'Lato', sans-serif;
        color: #556b2f;
        text-align: center;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    /* Chat Message Styling */
    .stChatMessage {
        background-color: transparent;
    }
    .stChatMessage[data-testid="stChatMessage"]:nth-child(odd),
    .stChatMessage[data-testid="stChatMessage"]:nth-child(even) {
        color: #333333 !important;
    }
    
    /* Force text color on all inner elements */
    .stChatMessage p, 
    .stChatMessage div, 
    .stChatMessage li, 
    .stChatMessage span,
    .stChatMessage h1,
    .stChatMessage h2,
    .stChatMessage h3,
    .stChatMessage h4,
    .stChatMessage h5,
    .stChatMessage h6 {
        color: #333333 !important;
    }

    .stChatMessage[data-testid="stChatMessage"]:nth-child(odd) {
        background-color: #f9fbf7; /* Light greenish tint for assistant */
        border-radius: 15px;
        padding: 15px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    .stChatMessage[data-testid="stChatMessage"]:nth-child(even) {
        background-color: #ffffff; /* White for user */
        border-radius: 15px;
        padding: 15px;
        border: 1px solid #eee;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #f4f8f0;
        border-right: 1px solid #e1e8d5;
    }
    section[data-testid="stSidebar"] .stMarkdown, 
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3 {
        color: #2d5016 !important; /* Greenish dark text for sidebar */
    }
    
    /* Product Card in Sidebar */
    .product-card {
        background: linear-gradient(135deg, #2d5016 0%, #4a7c2a 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 10px rgba(45, 80, 22, 0.2);
    }
    .product-price {
        font-size: 1.4rem;
        font-weight: bold;
        color: #e8f5e9;
        margin-top: 0.5rem;
    }
    
    /* Input Field Styling */
    .stTextInput input {
        border-radius: 20px;
        border: 1px solid #d0d7de;
        padding: 10px 20px;
    }
    
    /* Button Styling */
    .stButton button {
        border-radius: 20px;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🌿 Ayurveda Chatbot - Chyavanprash Lehyam</h1>', unsafe_allow_html=True)
    
    # Sidebar with product info
    with st.sidebar:
        st.header("📦 Product Information")
        st.markdown(f"**{PRODUCT_INFO['name']}**")
        st.markdown(f"**Price:** {PRODUCT_INFO['price']}")
        st.markdown("---")
        st.subheader("Key Benefits")
        for benefit in PRODUCT_INFO['benefits']:
            st.markdown(f"✓ {benefit}")
        st.markdown("---")
        st.subheader("Key Ingredients")
        for ingredient in PRODUCT_INFO['ingredients']:
            st.markdown(f"• {ingredient.split(':')[0]}")
    
    # Initialize knowledge base
    try:
        kb = initialize_knowledge_base()
        
        if kb is None:
            st.error("Failed to initialize knowledge base. Please check PDF files.")
            st.stop()
    except Exception as e:
        st.error(f"Error initializing knowledge base: {str(e)}")
        st.info("Please ensure the PDF files are in the correct location and try refreshing the page.")
        st.stop()
    
    # LLM Configuration in Sidebar
    with st.sidebar:
        st.markdown("---")
        st.subheader("🤖 LLM Configuration")
        
        # Check if API key is already in environment
        env_api_key = os.getenv("GROQ_API_KEY")
        
        if not env_api_key:
            st.error("🚨 GROQ_API_KEY is missing from environment variables!")
            st.info("Please create a .env file with your GROQ_API_KEY to proceed.")
            st.stop()
        
        if 'groq_model' not in st.session_state:
            st.session_state.groq_model = "llama-3.3-70b-versatile"
        
        # Model selection
        model_options = [
            "llama-3.3-70b-versatile",
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768"
        ]
        selected_model = st.selectbox(
            "Model",
            options=model_options,
            index=0,
            help="Select the Groq model to use."
        )
        
        if selected_model != st.session_state.groq_model:
            st.session_state.groq_model = selected_model
            # Clear chatbot to reinitialize with new model
            if 'chatbot' in st.session_state:
                del st.session_state.chatbot
                
        api_key_to_use = env_api_key
    
    # Initialize Groq LLM with the API key
    llm_instance = None
    llm_status = "❌ Not Available"
    
    try:
        # Pass API key and model directly to GroqLLM constructor
        selected_model = st.session_state.get('groq_model', 'llama-3.3-70b-versatile')
        llm_instance = GroqLLM(model=selected_model, api_key=api_key_to_use)
        llm_status = f"✅ Active ({selected_model})"
    except Exception as e:
        error_msg = str(e)
        st.sidebar.error(f"LLM Error: {error_msg[:150]}")
        llm_status = f"⚠️ Error: {error_msg[:50]}"
        st.stop()
    
    # Show LLM status in sidebar
    with st.sidebar:
        st.markdown("---")
        st.subheader("📊 System Status")
        st.markdown(f"**LLM:** {llm_status}")
        st.markdown(f"**Knowledge Base:** ✅ Active")
        
        # Reset Chat Button
        if st.button("🔄 Reset Chat", type="primary"):
            st.session_state.messages = []
            # Re-add welcome message
            st.session_state.messages.append({
                'role': 'assistant',
                'content': st.session_state.chatbot.handle_greeting()
            })
            st.rerun()

    # Initialize chatbot (reinitialize if LLM instance changed)
    current_llm_id = id(llm_instance) if llm_instance else None
    if 'chatbot' not in st.session_state or st.session_state.get('last_llm_id') != current_llm_id:
        try:
            st.session_state.chatbot = AyurvedaChatbot(kb, PRODUCT_INFO, llm=llm_instance)
            st.session_state.last_llm_id = current_llm_id
        except Exception as e:
            st.error(f"Error initializing chatbot: {str(e)}")
            st.stop()
    
    # Initialize chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            'role': 'assistant',
            'content': st.session_state.chatbot.handle_greeting()
        })
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message['role']):
                st.markdown(message['content'])
    
    # Chat input
    # Add Conversation Starters
    st.markdown("### Suggested Questions")
    col1, col2, col3, col4 = st.columns(4)
    suggestion = None
    with col1:
        if st.button("🛡️ Immunity"):
            suggestion = "How does Chyavanprash help with immunity?"
    with col2:
        if st.button("🥣 Ingredients"):
            suggestion = "What are the key ingredients?"
    with col3:
        if st.button("👶 For Kids?"):
            suggestion = "Is it safe for children to consume?"
    with col4:
        if st.button("💰 Price"):
            suggestion = "What is the price of this product?"
            
    # Always render the chat input
    chat_input_val = st.chat_input("Ask me anything about Chyavanprash...")
    
    # Determine which input to use (button suggestion takes priority if clicked)
    user_input = suggestion or chat_input_val
    
    if user_input:
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': user_input
        })
        
        # Generate response
        with st.chat_message('user'):
            st.markdown(user_input)
        
        with st.chat_message('assistant'):
            with st.spinner("Thinking..."):
                try:
                    if st.session_state.chatbot.is_greeting(user_input):
                        # Use a short, chat-style greeting for user messages
                        response = st.session_state.chatbot.handle_greeting(short=True)
                    else:
                        # Warn if LLM is not active
                        if not llm_instance:
                            st.warning("⚠️ **Basic Search Mode:** No LLM configured. Please enter your Groq API Key in the sidebar for intelligent answers.")
                        elif st.session_state.chatbot.rag_graph is None:
                            st.warning("⚠️ **LLM Error:** System initialized but RAG graph failed. Check terminal for details.")
                            
                        response = st.session_state.chatbot.generate_response(user_input)
                    st.markdown(response)
                except Exception as e:
                    error_msg = f"I apologize, but I encountered an error processing your question. Please try rephrasing it or ask about product information, benefits, ingredients, or usage."
                    st.error(error_msg)
                    response = error_msg
                    st.exception(e)  # Show error details in development
        
        # Add assistant response
        st.session_state.messages.append({
            'role': 'assistant',
            'content': response
        })
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Powered by Ayurvedic Knowledge"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

