from sqlalchemy import Column, String, DateTime
from datetime import datetime
import uuid
from app.db import Base

class Proxy(Base):
    __tablename__ = "proxies"

    id = Column(String, primary_key=True, default=lambda: uuid.uuid4().hex)
    target_url = Column(String, nullable=False)
    rate_limit = Column(String, nullable=False)  # e.g., "10/min"
    api_key = Column(String, nullable=False, default=lambda: uuid.uuid4().hex)
    created_at = Column(DateTime, default=datetime.utcnow)
