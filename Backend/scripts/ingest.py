import os
import sys
from pathlib import Path
from typing import List, Dict
import PyPDF2
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag_pipeline import RAGPipeline


def parse_pdf(file_path: str) -> str:
    """Parse PDF file and extract text"""
    text = ""
    try:
        with open(file_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
    return text


def parse_txt(file_path: str) -> str:
    """Parse TXT file and extract text"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except Exception as e:
        print(f"Error parsing TXT {file_path}: {e}")
        return ""


def parse_md(file_path: str) -> str:
    """Parse MD file and extract text"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except Exception as e:
        print(f"Error parsing MD {file_path}: {e}")
        return ""


def parse_document(file_path: str) -> str:
    """Parse document based on file extension"""
    file_path_obj = Path(file_path)
    extension = file_path_obj.suffix.lower()
    
    if extension == ".pdf":
        return parse_pdf(file_path)
    elif extension == ".txt":
        return parse_txt(file_path)
    elif extension == ".md":
        return parse_md(file_path)
    else:
        print(f"Unsupported file type: {extension}")
        return ""


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Split text into chunks"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )
    chunks = text_splitter.split_text(text)
    return chunks


def ingest_documents(data_dir: str = "./data", persist_dir: str = "./vector_store"):
    """
    Main ingestion function
    
    Args:
        data_dir: Directory containing documents to ingest
        persist_dir: Directory to persist vector store
    """
    print(f"🚀 Starting ingestion from {data_dir}...")
    
    # Initialize RAG pipeline (ChromaDB only)
    rag_pipeline = RAGPipeline(persist_directory=persist_dir)
    
    # Find all documents
    data_path = Path(data_dir)
    if not data_path.exists():
        print(f"❌ Data directory {data_dir} does not exist!")
        return
    
    documents = []
    supported_extensions = [".pdf", ".txt", ".md"]
    
    for ext in supported_extensions:
        documents.extend(list(data_path.glob(f"**/*{ext}")))
    
    if not documents:
        print(f"❌ No documents found in {data_dir}")
        return
    
    print(f"📄 Found {len(documents)} documents to ingest")
    
    all_texts = []
    all_metadatas = []
    
    for doc_path in documents:
        print(f"\n📖 Processing: {doc_path.name}")
        text = parse_document(str(doc_path))
        
        if not text.strip():
            print(f"  ⚠️  Warning: No text extracted from {doc_path.name}")
            continue
        
        # Chunk the text
        chunks = chunk_text(text)
        print(f"  ✅ Created {len(chunks)} chunks")
        
        # Create metadata for each chunk
        for chunk in chunks:
            all_texts.append(chunk)
            all_metadatas.append({
                "source": str(doc_path),
                "filename": doc_path.name
            })
    
    if not all_texts:
        print("❌ No text extracted from any documents!")
        return
    
    print(f"\n📊 Total chunks: {len(all_texts)}")
    print("💾 Adding to vector store...")
    
    # Add to vector store
    rag_pipeline.add_documents(all_texts, all_metadatas)
    
    print(f"\n✅ Ingestion complete! {len(all_texts)} chunks stored in {persist_dir}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Ingest documents into vector store")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="./data",
        help="Directory containing documents to ingest"
    )
    parser.add_argument(
        "--persist-dir",
        type=str,
        default="./vector_store",
        help="Directory to persist vector store"
    )
    args = parser.parse_args()
    ingest_documents(args.data_dir, args.persist_dir)
