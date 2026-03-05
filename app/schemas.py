from pydantic import BaseModel
from datetime import datetime


class DeviceCreate(BaseModel):
    device_name: str
    site: str | None = None
    device_type: str | None = None


class DeviceOut(BaseModel):
    id: int
    device_name: str
    site: str | None
    device_type: str | None
    status: str
    last_seen: datetime

    class Config:
        from_attributes = True


class CommandRequest(BaseModel):
    payload: str