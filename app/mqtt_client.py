import asyncio
from asyncio_mqtt import Client
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Device
from datetime import datetime

MQTT_BROKER = "mqtt"
MQTT_PORT = 1883
MQTT_TOPIC = "devices/+/telemetry"

mqtt_client: Client | None = None


async def handle_message(topic, payload):
    print(f"📩 Received on {topic}: {payload}")

    parts = topic.split("/")
    device_name = parts[1]

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Device).where(Device.device_name == device_name)
        )
        device = result.scalar_one_or_none()

        if device:
            device.last_seen = datetime.utcnow()
            device.status = "online"
        else:
            device = Device(
                device_name=device_name,
                status="online",
                last_seen=datetime.utcnow()
            )
            session.add(device)

        await session.commit()


async def mqtt_listener():
    global mqtt_client

    mqtt_client = Client(MQTT_BROKER, MQTT_PORT)

    async with mqtt_client as client:
        async with client.unfiltered_messages() as messages:
            await client.subscribe(MQTT_TOPIC)

            async for message in messages:
                await handle_message(
                    message.topic,
                    message.payload.decode()
                )


async def publish_command(device_name: str, payload: str):
    if mqtt_client is None:
        raise RuntimeError("MQTT client not connected")

    topic = f"devices/{device_name}/commands"
    await mqtt_client.publish(topic, payload)