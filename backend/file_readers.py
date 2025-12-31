# backend/file_readers.py - File Reading Utilities

import os
import tempfile
from typing import Optional, Dict

class FileReader:
    """
    Utility class to read different file formats
    """
    
    @staticmethod
    def read_txt_file(file_path: str) -> Optional[str]:
        """
        Read TXT file
        """
        try:
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    return content
                except UnicodeDecodeError:
                    continue
            
            return None
        except Exception as e:
            print(f"Error reading TXT file: {e}")
            return None
    
    @staticmethod
    def read_pdf_file(file_path: str) -> Optional[str]:
        """
        Read PDF file using multiple methods
        """
        content = None
        
        # Try PyPDF2 first
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                text_parts = []
                for page in pdf_reader.pages:
                    text_parts.append(page.extract_text())
                content = '\n'.join(text_parts)
            
            if content and content.strip():
                return content
        except ImportError:
            print("PyPDF2 not installed. Install with: pip install PyPDF2")
        except Exception as e:
            print(f"PyPDF2 error: {e}")
        
        # Try pdfplumber as fallback
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                text_parts = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                content = '\n'.join(text_parts)
            
            if content and content.strip():
                return content
        except ImportError:
            print("pdfplumber not installed. Install with: pip install pdfplumber")
        except Exception as e:
            print(f"pdfplumber error: {e}")
        
        # Try pypdf as last resort
        try:
            import pypdf
            with open(file_path, 'rb') as f:
                pdf_reader = pypdf.PdfReader(f)
                text_parts = []
                for page in pdf_reader.pages:
                    text_parts.append(page.extract_text())
                content = '\n'.join(text_parts)
            
            if content and content.strip():
                return content
        except ImportError:
            pass
        except Exception as e:
            print(f"pypdf error: {e}")
        
        return content
    
    @staticmethod
    def read_file(file_path: str) -> Optional[Dict]:
        """
        Read file and return content with metadata
        """
        if not os.path.exists(file_path):
            return None
        
        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_name)[1].lower()
        
        content = None
        
        if file_ext == '.txt':
            content = FileReader.read_txt_file(file_path)
        elif file_ext == '.pdf':
            content = FileReader.read_pdf_file(file_path)
        else:
            return None
        
        if content is None or not content.strip():
            return None
        
        return {
            'name': file_name,
            'path': file_path,
            'extension': file_ext,
            'content': content,
            'size': len(content)
        }
    
    @staticmethod
    def save_uploaded_file(file_data: bytes, file_name: str) -> Optional[str]:
        """
        Save uploaded file to temporary location
        """
        try:
            # Create temp directory if it doesn't exist
            temp_dir = tempfile.gettempdir()
            upload_dir = os.path.join(temp_dir, 'plagiarism_uploads')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save file
            file_path = os.path.join(upload_dir, file_name)
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            return file_path
        except Exception as e:
            print(f"Error saving file: {e}")
            return None


class DocumentProcessor:
    """
    Process documents for plagiarism detection
    """
    
    def __init__(self):
        self.file_reader = FileReader()
    
    def process_file(self, file_path: str, doc_id: str = None) -> Optional[Dict]:
        """
        Process a single file
        """
        file_data = self.file_reader.read_file(file_path)
        
        if not file_data:
            return None
        
        if doc_id is None:
            doc_id = os.path.splitext(file_data['name'])[0]
        
        return {
            'id': doc_id,
            'name': file_data['name'],
            'content': file_data['content'],
            'path': file_path,
            'extension': file_data['extension'],
            'size': file_data['size']
        }
    
    def process_multiple_files(self, file_paths: list) -> list:
        """
        Process multiple files
        """
        documents = []
        
        for i, file_path in enumerate(file_paths):
            doc = self.process_file(file_path, doc_id=f"doc_{i+1}")
            if doc:
                documents.append(doc)
        
        return documents
    
    def process_submissions(self, submissions: list) -> list:
        """
        Process submissions from database
        Each submission should have 'submission_id', 'student_id', 'content'
        """
        documents = []
        
        for submission in submissions:
            if 'content' in submission and submission['content']:
                documents.append({
                    'id': submission.get('student_id', submission.get('submission_id')),
                    'name': f"Student: {submission.get('student_id', 'Unknown')}",
                    'content': submission['content'],
                    'submission_id': submission.get('submission_id')
                })
        
        return documents


# Installation check and helper
def check_dependencies():
    """
    Check if required libraries are installed
    """
    dependencies = {
        'PyPDF2': False,
        'pdfplumber': False,
        'pypdf': False
    }
    
    try:
        import PyPDF2
        dependencies['PyPDF2'] = True
    except ImportError:
        pass
    
    try:
        import pdfplumber
        dependencies['pdfplumber'] = True
    except ImportError:
        pass
    
    try:
        import pypdf
        dependencies['pypdf'] = True
    except ImportError:
        pass
    
    return dependencies


def print_installation_instructions():
    """
    Print installation instructions for PDF libraries
    """
    print("\n" + "="*60)
    print("PDF SUPPORT - INSTALLATION INSTRUCTIONS")
    print("="*60)
    print("\nTo enable PDF file support, install one of these:")
    print("\nOption 1 (Recommended):")
    print("  pip install PyPDF2")
    print("\nOption 2:")
    print("  pip install pdfplumber")
    print("\nOption 3:")
    print("  pip install pypdf")
    print("\nFor best results, install PyPDF2:")
    print("  pip install PyPDF2")
    print("="*60 + "\n")