"""Public Telegram endpoints omit credentials and raw recipient identifiers."""
from typing import Literal

from pydantic import BaseModel, StrictBool, model_validator

from .schemas import InputModel


class PreferencesPatch(InputModel):
    notifications_enabled: StrictBool | None = None
    simulation_opt_in: StrictBool | None = None

    @model_validator(mode="after")
    def nonempty(self):
        if not self.model_fields_set or any(getattr(self, key) is None for key in self.model_fields_set):
            raise ValueError("Provide a non-empty boolean preference patch.")
        return self


class PairingView(BaseModel):
    code: str
    expires_at: str
    deep_link: str | None


class DeliveryView(BaseModel):
    id: int
    status: str
    attempts: int
    transport: Literal["mock", "live"]
    kind: str
    created_at: str
    delivered_at: str | None
    last_error: str | None


class DeliveryPage(BaseModel):
    items: list[DeliveryView]
    limit: int
    offset: int
    has_more: bool


class AccountView(BaseModel):
    username: str | None
    linked_at: str


class SuccessView(BaseModel):
    at: str
    transport: Literal["mock", "live"]


class StatusView(BaseModel):
    configured: bool
    polling_enabled: bool
    transport: Literal["mock", "live"]
    mode: Literal["SIMULATION", "REAL"]
    linked: bool
    has_binding: bool
    pending_expires_at: str | None
    account: AccountView | None
    notifications_enabled: bool
    simulation_opt_in: bool
    simulation_delivery_allowed: bool
    delivery_enabled: bool
    last_delivery: DeliveryView | None
    last_success: SuccessView | None
