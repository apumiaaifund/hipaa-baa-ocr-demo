from __future__ import annotations

from src.mcp_server import handle_rpc, verify_hipaa_ocr


def test_mcp_hipaa() -> None:
    out = verify_hipaa_ocr(3, 30, 1200)
    assert out["capped_exposure_cents"] == 35581200
    assert out["breach_notice_required"] is True
    assert "result" in handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
