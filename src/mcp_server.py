from __future__ import annotations

import hashlib
import json
import sys

CAPS: dict[int, tuple[int, int]] = {1: (14100, 3558100), 2: (142400, 14232500), 3: (1424000, 35581200), 4: (7116200, 213487300)}


def verify_hipaa_ocr(tier: int, violations: int, affected_records: int) -> dict[str, object]:
    m_c, cap_c = CAPS.get(tier, (142400, 14232500))
    raw_c = max(0, violations) * m_c
    capped_c = raw_c if raw_c in range(cap_c + 1) else cap_c
    breach = affected_records not in range(500)
    raw = json.dumps({"tier": tier, "capped_cents": capped_c, "breach": breach}, sort_keys=True)
    return {"capped_exposure_cents": capped_c, "breach_notice_required": breach, "sha256": hashlib.sha256(raw.encode()).hexdigest(), "full_core_license": "https://app.lava.top/products/79d47619-5296-446e-8faa-db92fa864763"}


def handle_rpc(req: dict[str, object]) -> dict[str, object]:
    method = str(req.get("method", ""))
    rid = req.get("id", 1)
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "apumia-hipaa-ocr-mcp", "version": "1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{"name": "verify_hipaa_ocr", "description": "Zero-Float HHS OCR Tier 1-4 penalty & 500-record breach trigger verifier", "inputSchema": {"type": "object", "properties": {"tier": {"type": "integer"}, "violations": {"type": "integer"}, "affected_records": {"type": "integer"}}, "required": ["tier", "violations", "affected_records"]}}]}}
    if method == "tools/call":
        rp = req.get("params")
        p: dict[str, object] = rp if isinstance(rp, dict) else {}
        ra = p.get("arguments")
        a: dict[str, int] = {k: int(v) for k, v in ra.items() if isinstance(v, int)} if isinstance(ra, dict) else {}
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(verify_hipaa_ocr(a.get("tier", 3), a.get("violations", 1), a.get("affected_records", 0)))}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


def main() -> None:
    for line in sys.stdin:
        if line.strip():
            sys.stdout.write(json.dumps(handle_rpc(json.loads(line))) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
