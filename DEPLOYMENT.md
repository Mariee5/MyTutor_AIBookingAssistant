# Deployment Guide for Streamlit Cloud

## Prerequisites

- GitHub account
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))
- Google Gemini API key

## Steps to Deploy

### 1. Push to GitHub

Your code is now in a local Git repository. To push to GitHub:

```bash
# Create a new repository on GitHub (do not initialize with README)
# Then run these commands:

git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "New app"
3. Select your GitHub repository
4. Set the main file path: `main.py`
5. Click "Advanced settings"

### 3. Configure Secrets

In the "Secrets" section, add your configuration:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
GEMINI_MODEL = "gemini-pro"
ADMIN_PASSWORD = "your_admin_password_here"

# Optional: Email configuration
SMTP_EMAIL = "your_email@gmail.com"
SMTP_PASSWORD = "your_app_password"
```

### 4. Deploy

Click "Deploy!" and wait for the app to build and launch.

## Important Notes

- The `.gitignore` file excludes sensitive files like `secrets.toml` and database files
- All configuration should be done through Streamlit Cloud's secrets management
- The PDF file has been excluded from the repository as requested
- Vector store and database will be created automatically on first run

## Getting Your Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and add it to Streamlit Cloud secrets

## Post-Deployment

After deployment:

1. Test the chat functionality
2. Upload test PDFs through the Admin Dashboard
3. Create test bookings to verify database functionality
4. Access Admin Dashboard with your configured password

## Troubleshooting

**Build fails:**

- Check if all dependencies in `requirements.txt` are correct
- Verify Python version compatibility

**API errors:**

- Verify your Gemini API key is correct in secrets
- Check API key has not exceeded quota

**Database issues:**

- Database is created automatically on first run
- Streamlit Cloud provides persistent storage for SQLite databases

## Support

For issues, check:

- Streamlit Cloud logs (available in the app dashboard)
- README.md for application documentation
- SETUP_INSTRUCTIONS.md for local setup details
