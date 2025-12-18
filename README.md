# Ayurveda Chatbot - Chyavanprash Lehyam

An intelligent chatbot application that provides information about Chyavanprash Lehyam using Ayurvedic reference texts as knowledge base.

## Features

- 🤖 Interactive chatbot interface
- 📚 Knowledge base built from Ayurvedic texts (Astanga-hrdayam and Charaka Samhita)
- 💬 Answers questions about product, benefits, ingredients, and Ayurvedic properties
- 🌿 Free and open-source tools
- 🚀 Easy to deploy on Streamlit Cloud

## Setup Instructions

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** The first installation may take 5-10 minutes as it downloads:
- PyTorch (~75 MB)
- Sentence Transformers model
- FAISS library
- Other dependencies

### 3. Run the Application

**Option 1: Using the run script (macOS/Linux)**
```bash
./run.sh
```

**Option 2: Manual run**
```bash
source venv/bin/activate  # Activate venv first
streamlit run app.py
```

**Option 3: Direct run (if venv is activated)**
```bash
streamlit run app.py
```

The application will:
- Process PDF files on first run (may take 5-15 minutes depending on PDF size)
- Create embeddings and save them for faster subsequent runs
- Launch a web interface at `http://localhost:8501`

**Important:** 
- First run will take longer as it processes both PDF books and creates vector embeddings
- The knowledge base is cached after first run (`knowledge_base.pkl` and `knowledge_base.index`)
- Subsequent runs will be much faster (usually under 30 seconds)

## Project Structure

```
.
├── app.py                          # Main Streamlit application
├── chatbot.py                      # Chatbot logic and response generation
├── knowledge_base.py               # Vector embeddings and search
├── pdf_processor.py                # PDF text extraction
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── Astanga-hrdayam RH Singh.pdf    # Reference book 1
└── Charaka Samhita Text with English Tanslation - P.V. Sharma_text.pdf  # Reference book 2
```

## How It Works

1. **PDF Processing**: Extracts text from Ayurvedic reference books
2. **Embedding Creation**: Converts text into vector embeddings using sentence transformers
3. **Semantic Search**: Uses FAISS for fast similarity search
4. **Response Generation**: Combines product information with relevant text excerpts to answer questions

## Technologies Used

- **Streamlit**: Web interface
- **PyPDF2**: PDF text extraction
- **Sentence Transformers**: Text embeddings (free, runs locally)
- **FAISS**: Vector similarity search
- **NumPy**: Numerical operations

## Notes

- First run will take longer as it processes PDFs and creates embeddings
- Knowledge base is cached after first run for faster startup
- All tools are free and run locally (no API keys required)

## Testing

A comprehensive list of test questions is available in `test_questions.md`. This file contains:
- 69+ test questions covering all aspects of the product
- Questions about benefits, ingredients, usage, safety, and more
- A quick test set of 10 essential questions

Use these questions to test the chatbot's responses and ensure it's working correctly.

## Deployment

To deploy on Streamlit Cloud:
1. Push code to GitHub
2. Connect repository to Streamlit Cloud
3. Set Python version to 3.9+
4. Deploy!

