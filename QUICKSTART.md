# Quick Start Guide

## Setup (5 minutes)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Google Gemini API Key:**
   - Visit https://aistudio.google.com/app/apikey
   - Create a free API key
   - Copy the key

3. **Configure the app:**
   
   **Option A: Using .streamlit/secrets.toml (Recommended)**
   ```bash
   # Create secrets file
   mkdir -p .streamlit
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   
   # Edit .streamlit/secrets.toml and add:
   GEMINI_API_KEY = "your_gemini_api_key_here"
   GEMINI_MODEL = "gemini-pro"
   ADMIN_PASSWORD = "admin123"
   ```

   **Option B: Using environment variables**
   ```bash
   # Windows PowerShell
   $env:GEMINI_API_KEY="your_gemini_api_key_here"
   $env:ADMIN_PASSWORD="admin123"
   
   # Linux/Mac
   export GEMINI_API_KEY="your_gemini_api_key_here"
   export ADMIN_PASSWORD="admin123"
   ```

4. **Run the app:**
   ```bash
   streamlit run main.py
   ```

## First Steps

### 1. Upload PDFs (Admin)
- Click "📄 Upload PDFs" in sidebar
- Upload your service catalog, policies, FAQs, etc.
- Wait for processing (you'll see success messages)

### 2. Test RAG (Customer)
- Click "💬 Chat" in sidebar
- Ask: "What services do you offer?"
- The assistant will answer from your uploaded PDFs

### 3. Test Booking (Customer)
- In chat, say: "I want to book an appointment"
- Follow the prompts to provide:
  - Name
  - Email
  - Phone
  - Service type
  - Date (YYYY-MM-DD format)
  - Time (HH:MM format)
- Confirm the booking

### 4. View Bookings (Admin)
- Click "📊 Admin Dashboard"
- Enter password: `admin123` (or your custom password)
- View all bookings, search, filter, export

## Example PDFs to Upload

Create simple PDFs with content like:

**services_catalog.pdf:**
```
Our Services:
- Haircut: $30
- Hair Coloring: $80
- Styling: $40
- Massage: $60

Operating Hours:
Monday-Friday: 9 AM - 6 PM
Saturday: 10 AM - 4 PM
Sunday: Closed
```

**policies.pdf:**
```
Cancellation Policy:
- Cancel 24 hours before for full refund
- Cancel less than 24 hours: 50% refund
- No-show: No refund

Contact:
Email: info@salon.com
Phone: 555-0123
```

## Troubleshooting

**"No API key found" error:**
- Make sure GEMINI_API_KEY is set in secrets.toml or environment

**PDF upload fails:**
- Check PDF is not corrupted
- Try a smaller PDF first

**Booking not saving:**
- Check database permissions
- Database file is created at `db/bookings.db`

**Email not sending:**
- Email is optional - booking still saves
- To enable email, configure SMTP settings in secrets.toml

## Next Steps

- Customize the booking domain (salon/doctor/hotel/etc.)
- Add more PDFs with detailed information
- Test the full booking flow
- Deploy to Streamlit Cloud

