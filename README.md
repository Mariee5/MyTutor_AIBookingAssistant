# AI Booking Assistant

An AI-driven booking assistant built with Streamlit that supports RAG (Retrieval Augmented Generation) using uploaded PDFs, conversational booking flow, and an admin dashboard.

## Features

- 🤖 **RAG Chatbot**: Upload PDFs (service catalogs, policies, FAQs) and ask questions
- 📅 **Conversational Booking**: Multi-turn dialogue to collect booking information
- 💾 **Data Storage**: SQLite database for customers and bookings
- 📧 **Email Confirmation**: Send confirmation emails after booking
- 📊 **Admin Dashboard**: View and manage all bookings (password protected)
- 🧠 **Short-term Memory**: Maintains conversation context (last 25 messages)

## Project Structure

```
AI_UseCase/
├── app/
│   ├── main.py              # Main Streamlit app (legacy, use root main.py)
│   ├── chat_logic.py        # Intent detection + memory management
│   ├── booking_flow.py      # Slot filling + confirmation
│   ├── rag_pipeline.py      # PDF ingest + embeddings
│   ├── tools.py             # RAG/DB/email tools
│   ├── admin_dashboard.py  # Admin UI
│   └── config.py            # Configuration
├── db/
│   ├── database.py          # SQLite client
│   └── models.py            # Data models
├── main.py                  # Streamlit entry point
├── requirements.txt
├── README.md
└── .streamlit/
    └── secrets.toml.example # Configuration template
```

## Installation

1. **Clone the repository**
   ```bash
   cd "NeoStats AI Engineer Use Case/AI_UseCase"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up configuration**
   - Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
   - Fill in your API keys and configuration:
     ```toml
     GROQ_API_KEY = "your_groq_api_key_here"
     GROQ_MODEL = "llama-3.1-70b-versatile"
     ADMIN_PASSWORD = "admin123"
     ```

   Or set environment variables:
   ```bash
   export GROQ_API_KEY="your_key_here"
   export ADMIN_PASSWORD="admin123"
   ```

## Usage

### Running the Application

```bash
streamlit run main.py
```

### Workflow

1. **Upload PDFs** (Admin/Staff):
   - Go to "Upload PDFs" page
   - Upload service catalogs, policies, FAQs, etc.
   - PDFs are processed and stored in a vector database

2. **Chat with Assistant** (Customers):
   - Go to "Chat" page
   - Ask questions about services, policies, etc.
   - The assistant uses RAG to answer from uploaded PDFs

3. **Make a Booking** (Customers):
   - Say "I want to book an appointment" or similar
   - Assistant collects: name, email, phone, service type, date, time
   - Confirm details
   - Booking is saved and confirmation email is sent

4. **Admin Dashboard** (Admin):
   - Go to "Admin Dashboard"
   - Enter password (default: `admin123`)
   - View all bookings, search/filter, export data

## Configuration

### Environment Variables

- `GEMINI_API_KEY`: Your Google Gemini API key (required)
- `GEMINI_MODEL`: Model name (default: `gemini-pro`)
- `ADMIN_PASSWORD`: Admin dashboard password (default: `admin123`)
- `SMTP_EMAIL`: Email for sending confirmations (optional)
- `SMTP_PASSWORD`: Email password/app password (optional)

### Database

The application uses SQLite by default. The database file is created at `db/bookings.db`.

**Tables:**
- `customers`: customer_id, name, email, phone, created_at
- `bookings`: id, customer_id, booking_type, date, time, status, created_at

## API Keys

### Google Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key (free tier available)
3. Add it to `.streamlit/secrets.toml` or environment variables:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   GEMINI_MODEL = "gemini-pro"
   ```

### Email Configuration (Optional)
See `EMAIL_SETUP.md` for detailed email configuration instructions.
- For Gmail: Use App Password (not regular password)
- Email is optional - bookings still save without email
- Default: Email disabled (demo mode)

## Deployment to Streamlit Cloud

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to [Streamlit Cloud](https://streamlit.io/cloud)
   - Connect your GitHub repository
   - Set secrets in Streamlit Cloud dashboard:
     - `GROQ_API_KEY`
     - `ADMIN_PASSWORD`
     - `SMTP_EMAIL` (optional)
     - `SMTP_PASSWORD` (optional)
   - Deploy!

## Features Explained

### RAG (Retrieval Augmented Generation)
- PDFs are uploaded and processed into chunks
- Chunks are embedded and stored in FAISS vector store
- When users ask questions, relevant chunks are retrieved
- LLM generates answers using retrieved context

### Booking Flow
1. Intent detection: "I want to book..."
2. Slot filling: Collect name, email, phone, service, date, time
3. Validation: Check email format, date format, etc.
4. Confirmation: Show summary and ask for confirmation
5. Persistence: Save to database
6. Email: Send confirmation email

### Memory Management
- Keeps last 25 messages in conversation history
- Used for context in RAG queries and booking flow continuity

## Error Handling

The application handles:
- Invalid PDF uploads
- Database connection errors
- Email delivery failures
- Invalid user inputs (email, date, phone)
- Missing required fields

## Troubleshooting

**PDF upload fails:**
- Ensure PDFs are not corrupted
- Check file size (very large files may take time)

**No responses from assistant:**
- Check GROQ_API_KEY is set correctly
- Verify API key has credits

**Email not sending:**
- Check SMTP credentials
- For Gmail, use App Password (not regular password)
- Email failures don't block booking creation

**Database errors:**
- Ensure write permissions in `db/` directory
- SQLite database is created automatically

## License

This project is created for educational/assignment purposes.

