"""Owned plant and device lifecycle operations."""
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .config import Settings
from .database import Database, utc_text
from .errors import ApiError
from .models import Device, Plant
from .schemas import DeviceCreate, DevicePatch, DeviceProvisioned, DeviceView, PlantCreate, PlantPatch
from .security import issue_token, token_hash


def owned_plant(session: Session, owner_id: int, plant_id: int, *, active: bool = False) -> Plant:
    plant = session.scalar(select(Plant).where(Plant.owner_id == owner_id, Plant.id == plant_id))
    if plant is None:
        raise ApiError(404, "NOT_FOUND", "Plant not found.")
    if active and not plant.is_active:
        raise ApiError(409, "PLANT_INACTIVE", "The plant is inactive.")
    return plant


def owned_device(session: Session, owner_id: int, device_id: int) -> Device:
    device = session.scalar(select(Device).where(Device.owner_id == owner_id, Device.id == device_id))
    if device is None:
        raise ApiError(404, "NOT_FOUND", "Device not found.")
    return device


def create_plant(db: Database, owner_id: int, payload: PlantCreate) -> Plant:
    timestamp = utc_text(datetime.now(UTC))
    with db.session(write=True) as session:
        plant = Plant(owner_id=owner_id, **payload.model_dump(), is_active=True,
                      created_at=timestamp, updated_at=timestamp)
        session.add(plant)
        session.flush()
        return plant


def edit_plant(db: Database, owner_id: int, plant_id: int, payload: PlantPatch) -> Plant:
    with db.session(write=True) as session:
        plant = owned_plant(session, owner_id, plant_id, active=True)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(plant, key, value)
        plant.updated_at = utc_text(datetime.now(UTC))
        return plant


def deactivate_plant(db: Database, owner_id: int, plant_id: int) -> None:
    with db.session(write=True) as session:
        plant = owned_plant(session, owner_id, plant_id)
        if not plant.is_active:
            return
        timestamp = utc_text(datetime.now(UTC))
        plant.is_active = False
        plant.updated_at = timestamp
        session.execute(update(Device).where(Device.plant_id == plant_id, Device.is_active.is_(True)).values(
            is_active=False, credential_hash=None, updated_at=timestamp,
        ))


def create_device(db: Database, settings: Settings, owner_id: int, payload: DeviceCreate) -> DeviceProvisioned:
    if payload.device_kind != settings.app_mode.device_kind:
        raise ApiError(403, "DEVICE_MODE_MISMATCH", "That device kind is unavailable in this mode.")
    timestamp = utc_text(datetime.now(UTC))
    token = issue_token()
    with db.session(write=True) as session:
        owned_plant(session, owner_id, payload.plant_id, active=True)
        exists = session.scalar(select(Device.id).where(Device.device_identifier == payload.device_identifier))
        if exists is not None:
            raise ApiError(409, "DEVICE_IDENTIFIER_EXISTS", "The device identifier is unavailable.")
        device = Device(
            owner_id=owner_id, **payload.model_dump(), is_active=True,
            credential_hash=token_hash(settings, token, "device"), created_at=timestamp, updated_at=timestamp,
        )
        session.add(device)
        session.flush()
        return provisioned_view(device, token)


def edit_device(db: Database, owner_id: int, device_id: int, payload: DevicePatch) -> Device:
    with db.session(write=True) as session:
        device = owned_device(session, owner_id, device_id)
        if not device.is_active:
            raise ApiError(409, "DEVICE_INACTIVE", "The device is inactive.")
        if payload.plant_id is not None:
            owned_plant(session, owner_id, payload.plant_id, active=True)
            if device.plant_id != payload.plant_id:
                device.plant_id = payload.plant_id
                device.last_seen_at = None
        if payload.device_name is not None:
            device.device_name = payload.device_name
        device.updated_at = utc_text(datetime.now(UTC))
        return device


def rotate_device(db: Database, settings: Settings, owner_id: int, device_id: int) -> DeviceProvisioned:
    with db.session(write=True) as session:
        device = owned_device(session, owner_id, device_id)
        if not device.is_active:
            raise ApiError(409, "DEVICE_INACTIVE", "The device is inactive.")
        owned_plant(session, owner_id, device.plant_id, active=True)
        token = issue_token()
        device.credential_hash = token_hash(settings, token, "device")
        device.updated_at = utc_text(datetime.now(UTC))
        return provisioned_view(device, token)


def deactivate_device(db: Database, owner_id: int, device_id: int) -> None:
    with db.session(write=True) as session:
        device = owned_device(session, owner_id, device_id)
        if device.is_active:
            device.is_active = False
            device.credential_hash = None
            device.updated_at = utc_text(datetime.now(UTC))


def provisioned_view(device: Device, token: str) -> DeviceProvisioned:
    return DeviceProvisioned(**DeviceView.model_validate(device).model_dump(), device_token=token)
