"""Fetch AgentQuest badge tokenURIs (on-chain SVG metadata) via eth_call + curl."""
import json, subprocess, base64

RPC = "https://bsc-rpc.publicnode.com"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
AQBADGE = "0x26ad277193ff31bd086a47bf7b1d25a93573c989"
SEL = "0xc87b56dd"

def rpc(method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    out = subprocess.run(["curl", "-s", "--max-time", "30", RPC,
                          "-H", "Content-Type: application/json",
                          "-H", f"User-Agent: {UA}", "-d", payload],
                         capture_output=True, text=True)
    return json.loads(out.stdout)["result"]

def token_uri(token_id):
    data = SEL + f"{token_id:064x}"
    res = rpc("eth_call", [{"to": AQBADGE, "data": data}, "latest"])
    raw = bytes.fromhex(res[2:])
    # ABI string: offset(32) + length(32) + bytes
    ln = int.from_bytes(raw[32:64], "big")
    s = raw[64:64 + ln].decode()
    return s

for tid in (750, 751, 752):
    uri = token_uri(tid)
    print(f"--- token {tid} ---")
    print("uri prefix:", uri[:80])
    assert uri.startswith("data:application/json;base64,")
    meta = json.loads(base64.b64decode(uri.split(",", 1)[1]))
    print("name:", meta.get("name"))
    print("description:", (meta.get("description") or "")[:160])
    img = meta.get("image", "")
    print("image prefix:", img[:60])
    assert img.startswith("data:image/svg+xml;base64,")
    svg = base64.b64decode(img.split(",", 1)[1])
    open(f"/tmp/badge-{tid}.svg", "wb").write(svg)
    print(f"saved /tmp/badge-{tid}.svg ({len(svg)} bytes)")
