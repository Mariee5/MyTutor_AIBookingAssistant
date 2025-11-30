# Setup Instructions - Updated to Gemini

## ✅ Changes Made

1. **Switched from Groq to Google Gemini**
   - All LLM calls now use Gemini
   - Updated all imports and configurations

2. **Email Configuration**
   - Email is optional (works without it)
   - See `EMAIL_SETUP.md` for detailed email setup

## 🚀 Quick Setup

### Step 1: Install Dependencies

```bash
cd "NeoStats AI Engineer Use Case/AI_UseCase"
pip install -r requirements.txt
```

### Step 2: Get Gemini API Key

1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the API key

### Step 3: Configure API Key

**Option A: Using secrets.toml (Recommended)**

```bash
# Create secrets file
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Edit `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your_api_key_here"
GEMINI_MODEL = "gemini-pro"
ADMIN_PASSWORD = "admin123"
```

**Option B: Using Environment Variables**

Windows PowerShell:
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
$env:ADMIN_PASSWORD="admin123"
```

Linux/Mac:
```bash
export GEMINI_API_KEY="your_api_key_here"
export ADMIN_PASSWORD="admin123"
```

### Step 4: Run the Application

```bash
streamlit run main.py
```

The app will open in your browser at `http://localhost:8501`

## 📧 Email Setup (Optional)

Email is **optional**. Bookings will save even without email configuration.

To enable email:
1. See `EMAIL_SETUP.md` for detailed instructions
2. For Gmail: Use App Password (not regular password)
3. Add to `.streamlit/secrets.toml`:
   ```toml
   SMTP_EMAIL = "your_email@gmail.com"
   SMTP_PASSWORD = "your_app_password"
   ```

## ✅ Verify Installation

1. **Check API Key:**
   - Go to Chat page
   - Type "Hello"
   - Should get a response (not an error)

2. **Test PDF Upload:**
   - Go to "Upload PDFs"
   - Upload a test PDF
   - Should see "Processed successfully"

3. **Test Booking:**
   - Go to Chat
   - Say "I want to book an appointment"
   - Follow the prompts

4. **Test Admin Dashboard:**
   - Go to "Admin Dashboard"
   - Enter password: `admin123`
   - Should see bookings list

## 🐛 Troubleshooting

**"No module named 'langchain_google_genai'"**
```bash
pip install langchain-google-genai
```

**"GEMINI_API_KEY not found"**
- Check `.streamlit/secrets.toml` exists
- Verify API key is correct
- Try setting environment variable instead

**"Email not sending"**
- This is OK! Bookings still save
- See `EMAIL_SETUP.md` to configure email

**Import errors**
- Make sure you're running from the correct directory
- Run: `streamlit run main.py` (not `app.py`)

## 📝 Next Steps

1. Upload some PDFs (service catalogs, policies, FAQs)
2. Test the RAG functionality
3. Make a test booking
4. Check the admin dashboard
5. (Optional) Configure email for confirmations

## 🎯 Key Files

- `main.py` - Entry point (run this!)
- `app/chat_logic.py` - Chat processing
- `app/booking_flow.py` - Booking logic
- `app/rag_pipeline.py` - RAG with Gemini
- `app/tools.py` - RAG, Booking, Email tools
- `app/admin_dashboard.py` - Admin UI
- `db/database.py` - Database operations

## 💡 Tips

- Gemini API has a free tier with generous limits
- No email needed for testing - bookings save to SQLite
- Admin password is `admin123` by default (change in secrets.toml)
- Database file: `db/bookings.db` (created automatically)

