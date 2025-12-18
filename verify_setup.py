#!/usr/bin/env python3
"""
Quick verification script to check if all dependencies are installed correctly
"""
import sys

def check_imports():
    """Check if all required modules can be imported"""
    errors = []
    success = []
    
    modules = [
        ('streamlit', 'Streamlit'),
        ('PyPDF2', 'PyPDF2'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('faiss', 'FAISS'),
        ('numpy', 'NumPy'),
        ('torch', 'PyTorch'),
        ('groq', 'Groq SDK'),
    ]
    
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            success.append(f"✓ {display_name}")
        except ImportError as e:
            errors.append(f"✗ {display_name}: {e}")
    
    print("=" * 50)
    print("Dependency Check")
    print("=" * 50)
    
    if success:
        print("\nSuccessfully imported:")
        for item in success:
            print(f"  {item}")
    
    if errors:
        print("\nFailed to import:")
        for item in errors:
            print(f"  {item}")
        print("\nPlease install missing dependencies:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All dependencies are installed correctly!")
        return True

def check_files():
    """Check if required files exist"""
    import os
    
    required_files = [
        'app.py',
        'chatbot.py',
        'knowledge_base.py',
        'pdf_processor.py',
        'requirements.txt',
    ]
    
    pdf_files = [
        'Astanga-hrdayam RH Singh.pdf',
        'Charaka Samhita Text with English Tanslation - P.V. Sharma_text.pdf'
    ]
    
    print("\n" + "=" * 50)
    print("File Check")
    print("=" * 50)
    
    missing = []
    found = []
    
    for file in required_files:
        if os.path.exists(file):
            found.append(f"✓ {file}")
        else:
            missing.append(f"✗ {file}")
    
    print("\nRequired Python files:")
    for item in found + missing:
        print(f"  {item}")
    
    print("\nPDF files:")
    for pdf in pdf_files:
        if os.path.exists(pdf):
            print(f"  ✓ {pdf}")
        else:
            print(f"  ⚠ {pdf} (not found - will be needed for knowledge base)")
    
    return len(missing) == 0

if __name__ == "__main__":
    print("\nAyurveda Chatbot - Setup Verification\n")
    
    imports_ok = check_imports()
    files_ok = check_files()
    
    print("\n" + "=" * 50)
    if imports_ok and files_ok:
        print("✓ Setup verification complete! Ready to run.")
        print("\nTo start the app, run:")
        print("  streamlit run app.py")
        sys.exit(0)
    else:
        print("✗ Setup verification failed. Please fix the issues above.")
        sys.exit(1)

