"""
RAG Pipeline for PDF processing and retrieval
"""
import os
from typing import List, Dict
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage
from app.config import GEMINI_API_KEY, GEMINI_MODEL, VECTOR_STORE_PATH, CHUNK_SIZE, CHUNK_OVERLAP

# Initialize embeddings (using HuggingFace for compatibility)
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def load_pdf(file_path: str) -> List:
    """Load and extract text from PDF"""
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        return documents
    except Exception as e:
        raise Exception(f"Error loading PDF: {str(e)}")

def chunk_documents(documents: List) -> List:
    """Split documents into chunks"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)
    return chunks

def create_vector_store(chunks: List, store_name: str = "default"):
    """Create or update vector store"""
    os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
    store_path = os.path.join(VECTOR_STORE_PATH, store_name)
    
    if os.path.exists(store_path):
        # Load existing vector store - try with and without the parameter
        try:
            # Try with the parameter (newer FAISS versions)
            vector_store = FAISS.load_local(store_path, embeddings, allow_dangerous_deserialization=True)
        except TypeError:
            # Fallback for older FAISS versions
            try:
                vector_store = FAISS.load_local(store_path, embeddings)
            except Exception as e:
                # If both fail, recreate the store
                print(f"Error loading vector store: {e}. Recreating...")
                vector_store = FAISS.from_documents(chunks, embeddings)
        # Add new chunks
        vector_store.add_documents(chunks)
    else:
        # Create new vector store
        vector_store = FAISS.from_documents(chunks, embeddings)
    
    # Save vector store
    vector_store.save_local(store_path)
    return vector_store

def load_vector_store(store_name: str = "default"):
    """Load existing vector store"""
    store_path = os.path.join(VECTOR_STORE_PATH, store_name)
    
    if not os.path.exists(store_path):
        return None
    
    try:
        # Try with the parameter (newer FAISS versions)
        try:
            vector_store = FAISS.load_local(store_path, embeddings, allow_dangerous_deserialization=True)
            return vector_store
        except TypeError:
            # Fallback for older FAISS versions
            vector_store = FAISS.load_local(store_path, embeddings)
            return vector_store
    except Exception as e:
        print(f"Error loading vector store: {str(e)}")
        return None

def get_rag_response(query: str, conversation_history: List[Dict], vector_store, return_raw_text: bool = False) -> str:
    """Get RAG-based response using vector store and LLM
    
    Args:
        query: User's question
        conversation_history: Conversation history
        vector_store: Vector store with PDF content
        return_raw_text: If True, return raw extracted text from PDFs (faster, direct)
    """
    if vector_store is None:
        return "No knowledge base available. Please upload PDFs first."
    
    try:
        # Create retriever - get more chunks for comprehensive answers
        retriever = vector_store.as_retriever(search_kwargs={"k": 5})
        
        # Retrieve relevant documents (use invoke for newer langchain versions)
        try:
            docs = retriever.invoke(query)
        except AttributeError:
            # Fallback for older versions
            docs = retriever.get_relevant_documents(query)
        
        if not docs:
            return "I couldn't find relevant information in the uploaded documents. Please make sure PDFs are uploaded."
        
        # Extract text from documents
        retrieved_context = "\n\n---\n\n".join([doc.page_content for doc in docs])
        
        # If return_raw_text is True or query is about services/listings, return formatted text directly
        query_lower = query.lower()
        is_listing_query = any(keyword in query_lower for keyword in [
            "services", "available", "what are", "list", "options", "offer", "provide"
        ])
        
        if return_raw_text or is_listing_query:
            # Return formatted text directly from PDFs
            formatted_response = f"""Based on the information from our documents:

{retrieved_context}

Is there anything specific you'd like to know more about?"""
            return formatted_response
        
        # Otherwise, use LLM to generate a natural response
        try:
            # Initialize LLM (Gemini)
            llm = ChatGoogleGenerativeAI(
                google_api_key=GEMINI_API_KEY,
                model=GEMINI_MODEL,
                temperature=0.7,
                convert_system_message_to_human=True
            )
            
            # Create a concise prompt (limit context to avoid token limits)
            limited_context = retrieved_context[:2000]
            prompt = f"""Based on the following information from our documents, answer the user's question in a helpful and friendly way:

{limited_context}

User question: {query}

Provide a clear, helpful answer. If the information isn't in the context, say so politely."""
            
            messages = [HumanMessage(content=prompt)]
            response = llm.invoke(messages)
            return response.content
            
        except Exception as llm_error:
            # If LLM fails, return the raw text
            return f"""Based on the information from our documents:

{retrieved_context[:1500]}

(Note: I'm showing you the relevant information directly from our documents.)"""
        
    except Exception as e:
        return f"I encountered an error while searching the documents: {str(e)}. Please try again or re-upload your PDFs."
