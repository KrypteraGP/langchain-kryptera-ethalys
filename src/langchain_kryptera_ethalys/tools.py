import json
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from .client import KrypteraClient, EthalysClient


class KrypteraPulseInput(BaseModel):
    sid: str = Field(..., description="Session or agent run identifier (max 64 chars)")
    act: str = Field(..., description="Action or tool name being executed (max 64 chars)")
    res: Optional[str] = Field(None, description="Target resource identifier (max 64 chars)")
    srv: Optional[str] = Field(None, description="MCP server or service name (max 64 chars)")
    raw_payload: Optional[str] = Field(None, description="Optional raw text/arguments hashed locally via SHA-256")


class KrypteraPulseTool(BaseTool):
    name: str = "kryptera_security_pulse"
    description: str = "Validates an AI agent action against Kryptera GP Cloud 3-layer Post-Quantum security in <2ms."
    args_schema: Type[BaseModel] = KrypteraPulseInput
    api_key: str
    base_url: str = "https://krypteragp.com"

    def _run(self, sid: str, act: str, res: Optional[str] = None, srv: Optional[str] = None, raw_payload: Optional[str] = None) -> str:
        client = KrypteraClient(api_key=self.api_key, base_url=self.base_url)
        return json.dumps(client.pulse(sid=sid, act=act, res=res, srv=srv, raw_payload=raw_payload))


class EthalysPermissionInput(BaseModel):
    operation_id: str = Field(..., description="Unique idempotency key for the payment or outbound send")
    operation_type: str = Field("PAYMENT", description="Operation category, e.g., PAYMENT or OUTBOUND_SEND")
    action: str = Field("payment.transfer", description="Specific action identifier")
    beneficiary_identifier: Optional[str] = Field(None, description="Raw recipient ID/email/account hashed locally via SHA-256")
    amount_cents: Optional[int] = Field(None, description="Amount in minor currency units (e.g., 5000 = $50.00)")
    currency: str = Field("USD", description="3-letter ISO currency code")
    actor_id: str = Field("agent-1", description="Identifier of the requesting AI agent")


class EthalysPermissionTool(BaseTool):
    name: str = "ethalys_verifiable_permission"
    description: str = "Requests deterministic authorization and an offline-verifiable ML-DSA-65 + Ed25519 receipt from Ethalys."
    args_schema: Type[BaseModel] = EthalysPermissionInput
    api_key: str
    base_url: str = "https://ethalys.com"

    def _run(self, operation_id: str, operation_type: str = "PAYMENT", action: str = "payment.transfer", beneficiary_identifier: Optional[str] = None, amount_cents: Optional[int] = None, currency: str = "USD", actor_id: str = "agent-1") -> str:
        client = EthalysClient(api_key=self.api_key, base_url=self.base_url)
        return json.dumps(client.evaluate(operation_id=operation_id, operation_type=operation_type, action=action, beneficiary_identifier=beneficiary_identifier, amount_cents=amount_cents, currency=currency, actor_id=actor_id))
