from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import asyncio

from app.database import engine, Base, AsyncSessionLocal
from app.models import Device
from app.schemas import DeviceCreate, DeviceOut, CommandRequest
from app.mqtt_client import mqtt_listener, publish_command

app = FastAPI()


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    asyncio.create_task(mqtt_listener())


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# ✅ Register device
@app.post("/devices", response_model=DeviceOut)
async def register_device(
    device: DeviceCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Device).where(Device.device_name == device.device_name)
    )
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Device already exists")

    new_device = Device(
        device_name=device.device_name,
        site=device.site,
        device_type=device.device_type,
        status="offline"
    )

    db.add(new_device)
    await db.commit()
    await db.refresh(new_device)

    return new_device


# ✅ List devices
@app.get("/devices", response_model=list[DeviceOut])
async def list_devices(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Device))
    return result.scalars().all()


# ✅ Send command to device
@app.post("/devices/{device_name}/command")
async def send_command(
    device_name: str,
    command: CommandRequest,
):
    await publish_command(device_name, command.payload)
    return {"message": "Command sent"}