"""
PDF Processor Module
Extracts and processes text from Ayurvedic reference books
"""
import PyPDF2
import os
from typing import List, Dict

class PDFProcessor:
    def __init__(self, pdf_paths: List[str]):
        self.pdf_paths = pdf_paths
        self.documents = []
    
    def extract_text_from_pdf(self, pdf_path: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict[str, str]]:
        """Extract text from a PDF file and return as list of chunks"""
        text_chunks = []
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text and text.strip():
                            # Split page text into smaller chunks
                            page_chunks = self.chunk_text(text, chunk_size, overlap)
                            for chunk_idx, chunk in enumerate(page_chunks):
                                if chunk and chunk.strip():
                                    text_chunks.append({
                                        'text': chunk.strip(),
                                        'source': os.path.basename(pdf_path),
                                        'page': page_num + 1,
                                        'chunk': chunk_idx + 1
                                    })
                    except Exception as e:
                        print(f"Error processing page {page_num + 1} of {pdf_path}: {str(e)}")
                        continue
                        
        except FileNotFoundError:
            print(f"Error: PDF file not found: {pdf_path}")
        except Exception as e:
            print(f"Error processing {pdf_path}: {str(e)}")
        return text_chunks
    
    def process_all_pdfs(self) -> List[Dict[str, str]]:
        """Process all PDFs and return combined text chunks"""
        all_chunks = []
        for pdf_path in self.pdf_paths:
            if os.path.exists(pdf_path) and os.path.isfile(pdf_path):
                print(f"Processing: {pdf_path}")
                chunks = self.extract_text_from_pdf(pdf_path)
                if chunks:
                    all_chunks.extend(chunks)
                    print(f"Extracted {len(chunks)} chunks from {os.path.basename(pdf_path)}")
                else:
                    print(f"Warning: No text extracted from {pdf_path}")
            else:
                print(f"Warning: PDF file not found: {pdf_path}")
        
        print(f"Total chunks extracted: {len(all_chunks)}")
        return all_chunks
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """Split text into smaller chunks with overlap"""
        # Clean text
        text = ' '.join(text.split())
        
        # Split by sentences first for better chunking
        sentences = text.split('. ')
        words = text.split()
        
        # If text is short, return as single chunk
        if len(words) <= chunk_size:
            return [text]
        
        chunks = []
        current_chunk = []
        current_word_count = 0
        
        for sentence in sentences:
            sentence_words = sentence.split()
            sentence_word_count = len(sentence_words)
            
            # If adding this sentence would exceed chunk size, save current chunk
            if current_word_count + sentence_word_count > chunk_size and current_chunk:
                chunks.append('. '.join(current_chunk) + '.')
                # Start new chunk with overlap (last few sentences)
                overlap_sentences = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_sentences + [sentence]
                current_word_count = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_word_count += sentence_word_count
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('. '.join(current_chunk))
        
        return [chunk.strip() for chunk in chunks if chunk.strip()]

