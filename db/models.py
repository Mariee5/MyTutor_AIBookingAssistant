"""
Database models for the booking system
"""
from datetime import datetime
from typing import Optional

class Customer:
    """Customer model"""
    def __init__(self, customer_id: Optional[int] = None, name: str = "", 
                 email: str = "", phone: str = ""):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.phone = phone
    
    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone
        }

class Booking:
    """Booking model with enhanced fields"""
    def __init__(self, id: Optional[int] = None, customer_id: int = 0,
                 booking_type: str = "", 
                 start_date: str = "", end_date: str = "", duration: str = "",
                 start_time: str = "", end_time: str = "",
                 date: str = "", time: str = "",  # Keep for backward compatibility
                 status: str = "confirmed", created_at: Optional[str] = None):
        self.id = id
        self.customer_id = customer_id
        self.booking_type = booking_type
        self.start_date = start_date or date  # Use new field or fall back to old
        self.end_date = end_date
        self.duration = duration
        self.start_time = start_time or time  # Use new field or fall back to old
        self.end_time = end_time
        self.date = date or start_date  # Keep old field for compatibility
        self.time = time or start_time  # Keep old field for compatibility
        self.status = status
        self.created_at = created_at or datetime.now().isoformat()
    
    def to_dict(self):
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "booking_type": self.booking_type,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "duration": self.duration,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "date": self.date,  # Keep for compatibility
            "time": self.time,  # Keep for compatibility
            "status": self.status,
            "created_at": self.created_at
        }
