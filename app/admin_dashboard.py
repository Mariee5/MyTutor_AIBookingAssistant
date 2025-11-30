"""
Admin Dashboard for viewing and managing bookings
"""
import streamlit as st
from db.database import get_all_bookings, search_bookings
from datetime import datetime

def check_admin_access():
    """Check if user has admin access"""
    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False
    return st.session_state.admin_authenticated

def admin_login():
    """Admin login page"""
    st.markdown('<h1 class="main-heading"><span class="my">My</span> <span class="tutor">Tutor</span></h1>', unsafe_allow_html=True)
    st.title("Admin Dashboard - Login")
    st.markdown("---")
    
    password = st.text_input("Enter Admin Password", type="password", key="admin_password_input")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Login", use_container_width=True):
            from app.config import ADMIN_PASSWORD
            if password == ADMIN_PASSWORD:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password. Please try again.")
    
    with col2:
        if st.button("Back to Chat", use_container_width=True):
            st.session_state.admin_authenticated = False
            st.rerun()

def admin_dashboard():
    """Main admin dashboard with bookings and PDF upload"""
    st.markdown('<h1 class="main-heading"><span class="my">My</span> <span class="tutor">Tutor</span></h1>', unsafe_allow_html=True)
    st.title("Admin Dashboard")
    st.markdown("---")
    
    # Logout button
    col1, col2 = st.columns([1, 10])
    with col1:
        if st.button("Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()
    
    # Tabs for different admin functions
    tab1, tab2 = st.tabs(["📊 View Bookings", "📄 Upload PDFs"])
    
    with tab1:
        # Get all bookings
        bookings = get_all_bookings()
        
        if not bookings:
            st.info("No bookings yet.")
        else:
            # Statistics
            st.subheader("Statistics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Bookings", len(bookings))
            with col2:
                confirmed = len([b for b in bookings if b.get("status") == "confirmed"])
                st.metric("Confirmed", confirmed)
            with col3:
                pending = len([b for b in bookings if b.get("status") == "pending"])
                st.metric("Pending", pending)
            
            st.markdown("---")
            
            # Search and filter
            st.subheader("🔍 Search and Filter")
            col1, col2, col3 = st.columns([3, 2, 1])
            with col1:
                search_term = st.text_input(
                    "Search by name, email, phone, or service", 
                    "",
                    placeholder="Type to search...",
                    help="Search across customer names, emails, phone numbers, and service types"
                )
            with col2:
                status_filter = st.selectbox(
                    "Filter by status", 
                    ["All", "confirmed", "pending", "cancelled"],
                    help="Filter bookings by their current status"
                )
            with col3:
                st.write("")  # Spacer
                st.write("")  # Spacer
                if st.button("🔄 Reset", use_container_width=True):
                    st.rerun()
            
            # Filter bookings
            if search_term:
                filtered_bookings = search_bookings(search_term)
            else:
                filtered_bookings = bookings
            
            if status_filter != "All":
                filtered_bookings = [b for b in filtered_bookings if b.get("status") == status_filter]
            
            # Show search results info
            if search_term or status_filter != "All":
                st.info(f"📊 Showing {len(filtered_bookings)} of {len(bookings)} total bookings")
            
            st.markdown("---")
            
            # Display bookings
            if filtered_bookings:
                st.subheader(f"📋 Bookings ({len(filtered_bookings)})")
                
                for booking in filtered_bookings:
                    # Create a more detailed title for the expander
                    expander_title = f"🎫 Booking #{booking['id']} | {booking['name']} | {booking['email']} | {booking.get('date', booking.get('start_date', 'N/A'))}"
                    
                    with st.expander(expander_title):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**👤 Customer Information**")
                            st.write(f"**Name:** {booking['name']}")
                            st.write(f"**Email:** {booking['email']}")
                            st.write(f"**Phone:** {booking['phone']}")
                            st.write(f"**Service:** {booking['booking_type']}")
                        
                        with col2:
                            st.markdown("**📅 Booking Details**")
                            # Check if enhanced or legacy booking
                            if 'start_date' in booking and booking.get('start_date'):
                                st.write(f"**Start Date:** {booking['start_date']}")
                                st.write(f"**End Date:** {booking.get('end_date', 'N/A')}")
                                st.write(f"**Duration:** {booking.get('duration', 'N/A')}")
                                st.write(f"**Time:** {booking.get('start_time', 'N/A')} to {booking.get('end_time', 'N/A')}")
                            else:
                                st.write(f"**Date:** {booking.get('date', 'N/A')}")
                                st.write(f"**Time:** {booking.get('time', 'N/A')}")
                            
                            status = booking.get('status', 'confirmed')
                            status_emoji = "✅" if status == "confirmed" else "⏳" if status == "pending" else "❌"
                            st.write(f"**Status:** {status_emoji} {status.capitalize()}")
                            st.write(f"**Created:** {booking.get('created_at', 'N/A')}")
            else:
                st.info("No bookings found matching your search criteria.")
    
    with tab2:
        # PDF Upload Section
        st.subheader("Upload PDF Documents")
        st.markdown("""
        **Purpose:** Upload service catalogs, policies, FAQs, and other documents that the AI assistant will use to answer questions.
        
        **What to upload:**
        - Service catalogs (list of services, descriptions, pricing)
        - Policies (cancellation, refund, terms & conditions)
        - FAQs (frequently asked questions)
        - Operating hours and location information
        """)
        
        # Import required modules
        import shutil
        import os
        import tempfile
        from app.rag_pipeline import load_pdf, chunk_documents, create_vector_store
        from app.config import VECTOR_STORE_PATH
        
        # Clear vector store option
        if os.path.exists(VECTOR_STORE_PATH):
            st.markdown("---")
            col1, col2 = st.columns([3, 1])
            with col1:
                st.info("If experiencing upload errors, try clearing the vector store first.")
            with col2:
                if st.button("Clear Vector Store"):
                    try:
                        shutil.rmtree(VECTOR_STORE_PATH)
                        st.success("Vector store cleared!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        
        st.markdown("---")
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload PDF files with your business information"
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
                        
                        # Save temporarily
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.read())
                            tmp_path = tmp_file.name
                        
                        try:
                            documents = load_pdf(tmp_path)
                            chunks = chunk_documents(documents)
                            all_chunks.extend(chunks)
                            st.success(f"Processed {uploaded_file.name}: {len(chunks)} chunks")
                        except Exception as e:
                            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                        finally:
                            if os.path.exists(tmp_path):
                                try:
                                    os.unlink(tmp_path)
                                except:
                                    pass
                    
                    if all_chunks:
                        status_text.text("Creating vector store...")
                        vector_store = create_vector_store(all_chunks)
                        st.session_state.vector_store_loaded = True
                        st.success(f"Successfully processed {len(all_chunks)} chunks from {len(uploaded_files)} file(s)!")
                        st.info("Users can now ask questions in the chat.")
                    else:
                        st.warning("No chunks created. Check your PDF files.")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                finally:
                    progress_bar.empty()
                    status_text.empty()
