"""
Main Streamlit application entry point for My Tutor
"""
import streamlit as st
import os
import sys
import tempfile

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.chat_logic import process_user_message
from app.rag_pipeline import load_pdf, chunk_documents, create_vector_store
from app.admin_dashboard import admin_dashboard, check_admin_access, admin_login
from db.database import init_database
from app.config import MAX_MEMORY_MESSAGES

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title="My Tutor",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for My Tutor branding and styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Main content area - Dark background */
    .main {
        background-color: #1a1a1a;
        color: #ffffff;
    }
    
    /* Sidebar - Orange gradient theme */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FF8C42 0%, #FF7A2E 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    
    /* Sidebar text */
    [data-testid="stSidebar"] .css-1d391kg, 
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #ffffff !important;
    }
    
    /* Radio buttons in sidebar */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
    }
    
    /* Headers and titles */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        color: #ffffff;
    }
    
    /* Main heading style */
    .main-heading {
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        font-size: 42px;
        text-align: center;
        margin: 20px 0;
    }
    
    .main-heading .my {
        color: #ffffff;
    }
    
    .main-heading .tutor {
        color: #FF8C42;
    }
    
    /* Welcome message */
    .welcome-message {
        text-align: center;
        font-size: 16px;
        color: #e0e0e0;
        margin: 20px auto;
        max-width: 800px;
        line-height: 1.8;
    }
    
    .welcome-message ul {
        list-style: none;
        padding: 0;
    }
    
    .welcome-message li {
        margin: 10px 0;
    }
    
    /* Chat messages */
    .stChatMessage {
        background-color: #2d2d2d;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    
    /* User message */
    [data-testid="stChatMessageContent"] {
        color: #ffffff;
    }
    
    /* Input field */
    .stChatInputContainer {
        background-color: #2d2d2d;
    }
    
    .stChatInput input {
        background-color: #3d3d3d;
        color: #ffffff;
        border: 1px solid #FF8C42;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #FF8C42;
        color: #ffffff;
        border: none;
        border-radius: 5px;
        font-weight: 500;
        padding: 10px 20px;
    }
    
    .stButton button:hover {
        background-color: #ff7a2e;
    }
    
    /* Success messages - keep green */
    .stSuccess {
        background-color: #4CAF50;
        color: #ffffff;
    }
    
    /* Info messages */
    .stInfo {
        background-color: #2d2d2d;
        color: #e0e0e0;
        border-left: 4px solid #FF8C42;
    }
    
    /* Text color */
    p, span, div {
        color: #e0e0e0;
    }
    
    /* Links */
    a {
        color: #FF8C42;
    }
    
    a:hover {
        color: #ff7a2e;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background-color: #2d2d2d;
        border: 2px dashed #FF8C42;
        border-radius: 8px;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background-color: #FF8C42;
    }
    
    /* Markdown content */
    .stMarkdown {
        color: #e0e0e0;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #2d2d2d;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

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
    st.markdown('<h1 class="main-heading"><span class="my">My</span> <span class="tutor">Tutor</span></h1>', unsafe_allow_html=True)
    st.markdown("### Upload PDF Documents")
    st.markdown("""
    **Purpose:** Upload service catalogs, policies, FAQs, and other documents that the AI assistant will use to answer questions.
    
    **What to upload:**
    - Service catalogs (list of services, descriptions, pricing)
    - Policies (cancellation, refund, terms & conditions)
    - FAQs (frequently asked questions)
    - Operating hours and location information
    - Any other relevant business information
    """)
    
    # Add option to clear existing vector store if there are issues
    import shutil
    from app.rag_pipeline import VECTOR_STORE_PATH
    
    if os.path.exists(VECTOR_STORE_PATH):
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        with col1:
            st.info("If you're experiencing upload errors, try clearing the existing vector store first.")
        with col2:
            if st.button("Clear Vector Store", help="This will delete all previously uploaded PDF data"):
                try:
                    shutil.rmtree(VECTOR_STORE_PATH)
                    st.success("Vector store cleared! You can now upload PDFs fresh.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error clearing vector store: {str(e)}")
    
    st.markdown("---")
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload one or more PDF files containing your business information"
    )
    
    if uploaded_files:
        st.info(f"{len(uploaded_files)} file(s) selected")
        
        if st.button("Process and Upload PDFs", use_container_width=True):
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
                        st.success(f"Processed {uploaded_file.name}: {len(chunks)} chunks created")
                    except Exception as e:
                        error_msg = str(e)
                        # Provide more helpful error messages
                        if "FAISS" in error_msg or "allow_dangerous_deserialization" in error_msg:
                            st.error(f"Error processing {uploaded_file.name}: FAISS version issue. Try deleting the vector_store folder and re-uploading.")
                        else:
                            st.error(f"Error processing {uploaded_file.name}: {error_msg}")
                    finally:
                        # Clean up temp file
                        if os.path.exists(tmp_path):
                            try:
                                os.unlink(tmp_path)
                            except:
                                pass
                
                if all_chunks:
                    status_text.text("Creating vector store...")
                    # Create/update vector store
                    vector_store = create_vector_store(all_chunks)
                    st.session_state.vector_store_loaded = True
                    st.success(f"Successfully processed {len(all_chunks)} chunks from {len(uploaded_files)} file(s)!")
                    st.info("You can now ask questions about the uploaded documents in the chat.")
                else:
                    st.warning("No chunks were created. Please check your PDF files.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
            finally:
                progress_bar.empty()
                status_text.empty()

def chat_page():
    """Main chat interface"""
    st.markdown('<h1 class="main-heading"><span class="my">My</span> <span class="tutor">Tutor</span></h1>', unsafe_allow_html=True)
    
    # Centered welcome message
    st.markdown("""
    <div class="welcome-message">
        <p><strong>Welcome! I can help you with:</strong></p>
        <ul>
            <li>Making bookings and appointments</li>
        </ul>
        <p><strong>To make a booking</strong>, just say something like "I want to book an appointment" or "I need to make a booking"</p>
    </div>
    """, unsafe_allow_html=True)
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
                try:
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
                        
                except Exception as e:
                    error_msg = f"I encountered an error: {str(e)}. Please try again."
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

def main():
    """Main application"""
    # Sidebar navigation
    with st.sidebar:
        st.markdown('<h2 style="text-align: center; margin-bottom: 20px;"><span style="color: #ffffff;">My</span> <span style="color: #1a1a1a;">Tutor</span></h2>', unsafe_allow_html=True)
        st.markdown("---")
        
        # Navigation
        page = st.radio(
            "Navigate to:",
            ["Chat", "Admin Dashboard"],
            index=0
        )
        
        st.markdown("---")
        
        # Clear chat button
        if page == "Chat":
            if st.button("Clear Chat History", use_container_width=True):
                st.session_state.messages = []
                st.session_state.booking_data = {}
                st.session_state.is_booking_mode = False
                st.rerun()
    
    # Route to appropriate page
    if page == "Chat":
        chat_page()
    elif page == "Admin Dashboard":
        if check_admin_access():
            admin_dashboard()
        else:
            admin_login()

if __name__ == "__main__":
    main()

