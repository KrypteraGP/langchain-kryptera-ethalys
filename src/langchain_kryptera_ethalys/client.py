import hashlib
import json
from typing import Any, Dict, Optional
import httpx


class SecurityBlockError(RuntimeError):
    """Raised when Kryptera or Ethalys blocks or freezes an agent action (Fail-Closed)."""


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class KrypteraClient:
    """Zero-payload HTTP client for Kryptera GP Cloud (/v1/pulse)."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://krypteragp.com",
        timeout: float = 5.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def pulse(
        self,
        sid: str,
        act: str,
        res: Optional[str] = None,
        srv: Optional[str] = None,
        mt: Optional[str] = None,
        peer: Optional[str] = None,
        ctx: Optional[str] = None,
        raw_payload: Optional[str] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "sid": sid[:64],
            "act": act[:64],
        }
        if res:
            payload["res"] = res[:64]
        if srv:
            payload["srv"] = srv[:64]
        if mt:
            payload["mt"] = mt[:64]
        if peer:
            payload["peer"] = peer[:64]
        if ctx:
            payload["ctx"] = ctx[:64]
        if raw_payload:
            payload["action_hash"] = sha256_hex(raw_payload)

        headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(f"{self.base_url}/v1/pulse", json=payload, headers=headers)
            if resp.status_code == 403:
                raise SecurityBlockError(f"Kryptera EHRKAN blocked request (403): {resp.text}")
            resp.raise_for_status()
            return resp.json()


class EthalysClient:
    """Deterministic authorization client for Ethalys (/v1/evaluate)."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://ethalys.com",
        timeout: float = 5.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def evaluate(
        self,
        operation_id: str,
        operation_type: str = "PAYMENT",
        action: str = "payment.transfer",
        beneficiary_identifier: Optional[str] = None,
        beneficiary_hash: Optional[str] = None,
        amount_cents: Optional[int] = None,
        currency: str = "USD",
        actor_type: str = "AI_AGENT",
        actor_id: str = "langchain-agent",
    ) -> Dict[str, Any]:
        resolved_hash = beneficiary_hash or (
            sha256_hex(beneficiary_identifier) if beneficiary_identifier else sha256_hex(operation_id)
        )
        payload: Dict[str, Any] = {
            "operation_id": operation_id,
            "operation_type": operation_type,
            "action": action,
            "beneficiary_hash": resolved_hash,
            "currency": currency,
            "actor_type": actor_type,
            "actor_id": actor_id,
        }
        if amount_cents is not None:
            payload["amount_cents"] = amount_cents

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(f"{self.base_url}/v1/evaluate", json=payload, headers=headers)
            if resp.status_code == 403:
                raise SecurityBlockError(f"Ethalys EHRKAN blocked request (403): {resp.text}")
            resp.raise_for_status()
            return resp.json()
