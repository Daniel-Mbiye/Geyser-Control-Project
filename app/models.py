from sqlalchemy import Column, Integer, String, TIMESTAMP
from datetime import datetime
from app.database import Base

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_name = Column(String, unique=True, index=True, nullable=False)
    site = Column(String)
    device_type = Column(String)
    status = Column(String, default="offline")
    last_seen = Column(TIMESTAMP, default=datetime.utcnow)