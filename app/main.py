"""
Main Streamlit application for AI Booking Assistant
"""
import streamlit as st
import os
import tempfile
from app.chat_logic import process_user_message
from app.rag_pipeline import load_pdf, chunk_documents, create_vector_store
from app.admin_dashboard import admin_dashboard, check_admin_access, admin_login
from db.database import init_database
from app.config import MAX_MEMORY_MESSAGES

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title="AI Booking Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "booking_data" not in st.session_state:
    st.session_state.booking_data = {}

if "is_booking_mode" not in st.session_state:
    st.session_state.is_booking_mode = False

if "vector_store_loaded" not in st.session_state:
    st.session_state.vector_store_loaded = False

def pdf_upload_page():
    """PDF upload page for admins"""
    st.title("📄 Upload PDF Documents")
    st.markdown("""
    **Purpose:** Upload service catalogs, policies, FAQs, and other documents that the AI assistant will use to answer questions.
    
    **What to upload:**
    - Service catalogs (list of services, descriptions, pricing)
    - Policies (cancellation, refund, terms & conditions)
    - FAQs (frequently asked questions)
    - Operating hours and location information
    - Any other relevant business information
    """)
    st.markdown("---")
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload one or more PDF files containing your business information"
    )
    
    if uploaded_files:
        st.info(f"📎 {len(uploaded_files)} file(s) selected")
        
        if st.button("📤 Process and Upload PDFs", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            all_chunks = []
            
            try:
                for idx, uploaded_file in enumerate(uploaded_files):
                    status_text.text(f"Processing {uploaded_file.name}...")
                    progress_bar.progress((idx + 1) / len(uploaded_files))
                    
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(uploaded_file.read())
                        tmp_path = tmp_file.name
                    
                    try:
                        # Load PDF
                        documents = load_pdf(tmp_path)
                        # Chunk documents
                        chunks = chunk_documents(documents)
                        all_chunks.extend(chunks)
                        st.success(f"✅ Processed {uploaded_file.name}: {len(chunks)} chunks created")
                    except Exception as e:
                        st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
                    finally:
                        # Clean up temp file
                        os.unlink(tmp_path)
                
                if all_chunks:
                    status_text.text("Creating vector store...")
                    # Create/update vector store
                    vector_store = create_vector_store(all_chunks)
                    st.session_state.vector_store_loaded = True
                    st.success(f"✅ Successfully processed {len(all_chunks)} chunks from {len(uploaded_files)} file(s)!")
                    st.info("💡 You can now ask questions about the uploaded documents in the chat.")
                else:
                    st.warning("⚠️ No chunks were created. Please check your PDF files.")
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
            finally:
                progress_bar.empty()
                status_text.empty()

def chat_page():
    """Main chat interface"""
    st.title("💬 AI Booking Assistant")
    st.markdown("""
    Welcome! I can help you with:
    - 📚 Answering questions about services, policies, and information (using uploaded documents)
    - 📅 Making bookings and appointments
    
    **To make a booking**, just say something like "I want to book an appointment" or "I need to make a booking"
    """)
    st.markdown("---")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Process message and get response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = process_user_message(
                    user_message=prompt,
                    conversation_history=st.session_state.messages,
                    booking_data=st.session_state.booking_data,
                    is_booking_mode=st.session_state.is_booking_mode
                )
                
                # Update session state
                st.session_state.booking_data = result["booking_data"]
                st.session_state.is_booking_mode = result["is_booking_mode"]
                
                # Display response
                st.markdown(result["response"])
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": result["response"]})
        
        # Manage memory (keep only last N messages)
        if len(st.session_state.messages) > MAX_MEMORY_MESSAGES:
            st.session_state.messages = st.session_state.messages[-MAX_MEMORY_MESSAGES:]

def main():
    """Main application"""
    # Sidebar navigation
    with st.sidebar:
        st.title("🤖 AI Booking Assistant")
        st.markdown("---")
        
        # Navigation
        page = st.radio(
            "Navigate to:",
            ["💬 Chat", "📄 Upload PDFs", "📊 Admin Dashboard"],
            index=0
        )
        
        st.markdown("---")
        
        # Clear chat button
        if page == "💬 Chat":
            if st.button("🗑️ Clear Chat History", use_container_width=True):
                st.session_state.messages = []
                st.session_state.booking_data = {}
                st.session_state.is_booking_mode = False
                st.rerun()
        
        # Info section
        st.markdown("### ℹ️ About")
        st.markdown("""
        This AI Booking Assistant uses:
        - **RAG** (Retrieval Augmented Generation) to answer questions from uploaded PDFs
        - **Conversational AI** to help with bookings
        - **Multi-turn dialogue** to collect booking information
        """)
    
    # Route to appropriate page
    if page == "💬 Chat":
        chat_page()
    elif page == "📄 Upload PDFs":
        pdf_upload_page()
    elif page == "📊 Admin Dashboard":
        if check_admin_access():
            admin_dashboard()
        else:
            admin_login()

if __name__ == "__main__":
    main()

