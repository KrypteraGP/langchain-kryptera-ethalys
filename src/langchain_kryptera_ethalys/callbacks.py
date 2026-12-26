from typing import Any, Dict, Optional
from uuid import UUID
from langchain_core.callbacks import BaseCallbackHandler
from .client import KrypteraClient, SecurityBlockError


class KrypteraGuardCallback(BaseCallbackHandler):
    def __init__(self, api_key: str, session_id: str = "default-session", base_url: str = "https://krypteragp.com", fail_closed: bool = True) -> None:
        super().__init__()
        self.client = KrypteraClient(api_key=api_key, base_url=base_url)
        self.session_id = session_id
        self.fail_closed = fail_closed

    def on_tool_start(self, serialized: Dict[str, Any], input_str: str, *, run_id: UUID, parent_run_id: Optional[UUID] = None, **kwargs: Any) -> Any:
        tool_name = serialized.get("name", "unknown_tool")
        try:
            verdict = self.client.pulse(sid=self.session_id, act=tool_name, res=str(run_id)[:64], raw_payload=input_str)
            status = str(verdict.get("status", verdict.get("decision", ""))).upper()
            if status in {"BLOCKED", "FROZEN_ALERT"}:
                raise SecurityBlockError(f"Kryptera halted tool {tool_name} with verdict: {status}")
        except SecurityBlockError:
            raise
        except Exception as exc:
            if self.fail_closed:
                raise SecurityBlockError(f"Kryptera Fail-Closed error on {tool_name}: {exc}") from exc
