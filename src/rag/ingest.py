"""Document ingestion and chunking for RAG system."""

import os
import PyPDF2
from typing import List, Dict, Tuple
from pathlib import Path
import hashlib


class DocumentIngester:
    """Handles document ingestion, chunking, and text extraction."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize ingester.
        
        Args:
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def extract_pages_from_pdf(self, pdf_path: str) -> List[Tuple[int, str]]:
        """
        Extract text from PDF file page by page.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of tuples (page_number, page_text)
        """
        pages = []
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for i, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text:
                        pages.append((i + 1, text))
        except Exception as e:
            raise Exception(f"Error reading PDF {pdf_path}: {e}")
        
        return pages

    def extract_text_from_file(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Extract text from a text file.
        
        Args:
            file_path: Path to text file
            
        Returns:
            List of tuples (page_number, page_text). Treating whole file as page 1.
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
                return [(1, text)]
        except Exception as e:
            raise Exception(f"Error reading file {file_path}: {e}")
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to chunks
            
        Returns:
            List of chunk dictionaries with 'text' and 'metadata' keys
        """
        chunks = []
        start = 0
        chunk_id = metadata.get("chunk_id_start", 0) if metadata else 0
        
        # If text is shorter than chunk size, return it as one chunk
        if len(text) <= self.chunk_size:
            chunk_metadata = {
                "chunk_id": chunk_id,
                "start": 0,
                "end": len(text),
                **(metadata or {})
            }
            # Remove internal helper key if present
            if "chunk_id_start" in chunk_metadata:
                del chunk_metadata["chunk_id_start"]
                
            chunks.append({
                "text": text,
                "metadata": chunk_metadata
            })
            return chunks
        
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            # Skip very small chunks at the end unless it's the only chunk
            if len(chunk_text) < 50 and len(chunks) > 0:
                break
            
            chunk_metadata = {
                "chunk_id": chunk_id,
                "start": start,
                "end": end,
                **(metadata or {})
            }
            # Remove internal helper key
            if "chunk_id_start" in chunk_metadata:
                del chunk_metadata["chunk_id_start"]
            
            chunks.append({
                "text": chunk_text,
                "metadata": chunk_metadata
            })
            
            start = end - self.chunk_overlap
            chunk_id += 1
        
        return chunks
    
    def ingest_directory(self, directory: str) -> List[Dict]:
        """
        Ingest all PDFs and text files from a directory.
        
        Args:
            directory: Directory containing files
            
        Returns:
            List of all chunks from all documents
        """
        all_chunks = []
        path = Path(directory)
        
        if not path.exists():
            raise ValueError(f"Directory {directory} does not exist")
        
        files = list(path.glob("*.pdf")) + list(path.glob("*.txt")) + list(path.glob("*.md"))
        
        if not files:
            raise ValueError(f"No compatible files (.pdf, .txt, .md) found in {directory}")
        
        for file_path in files:
            print(f"Ingesting {file_path.name}...")
            
            # Generate document hash
            doc_hash = hashlib.md5(str(file_path).encode()).hexdigest()[:8]
            
            # Extract pages
            if file_path.suffix.lower() == '.pdf':
                pages = self.extract_pages_from_pdf(str(file_path))
            else:
                pages = self.extract_text_from_file(str(file_path))
            
            doc_chunk_count = 0
            for page_num, page_text in pages:
                metadata = {
                    "source": str(file_path),
                    "filename": file_path.name,
                    "doc_id": doc_hash,
                    "page": page_num,
                    "chunk_id_start": doc_chunk_count
                }
                
                page_chunks = self.chunk_text(page_text, metadata)
                all_chunks.extend(page_chunks)
                doc_chunk_count += len(page_chunks)
                
            print(f"  Created {doc_chunk_count} chunks from {file_path.name} ({len(pages)} pages)")
        
        return all_chunks
