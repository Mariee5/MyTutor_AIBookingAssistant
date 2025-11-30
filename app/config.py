"""
Configuration file for the booking assistant
"""
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration (Google Gemini)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or st.secrets.get("GEMINI_MODEL", "gemini-pro")

# Email Configuration (for sending confirmations)
# SMTP Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER") or st.secrets.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT") or st.secrets.get("SMTP_PORT", 587))
SMTP_EMAIL = os.getenv("SMTP_EMAIL") or st.secrets.get("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD") or st.secrets.get("SMTP_PASSWORD", "")

# SendGrid Configuration
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY") or st.secrets.get("SENDGRID_API_KEY", "")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL") or st.secrets.get("SENDGRID_FROM_EMAIL", "")
SENDGRID_FROM_NAME = os.getenv("SENDGRID_FROM_NAME") or st.secrets.get("SENDGRID_FROM_NAME", "My Tutor")

# Admin Dashboard Password
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD") or st.secrets.get("ADMIN_PASSWORD", "admin123")

# Vector Store Configuration
VECTOR_STORE_PATH = os.path.join(os.path.dirname(__file__), "..", "vector_store")
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Memory Configuration
MAX_MEMORY_MESSAGES = 25

# Feature Toggles
# Set to True to enable natural language date/time parsing (e.g., "December 5th for 1 week")
# Set to False to use simple date/time format (e.g., "2025-12-05" and "10:00 AM")
USE_NATURAL_LANGUAGE_DATES = os.getenv("USE_NATURAL_LANGUAGE_DATES", "false").lower() == "true" or st.secrets.get("USE_NATURAL_LANGUAGE_DATES", False)
