"""One minimal Edison login test. Prints status codes and response text only, never the key."""
import json, os, sys, datetime
import requests
BASE = "https://api.platform.edisonscientific.com"
key = os.environ.get("EDISON_PLATFORM_API_KEY")
out = {"time_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
       "key_set": key is not None and key != "",
       "key_has_surrounding_whitespace": (key != key.strip()) if key else None}
def post(payload, label):
    r = requests.post(BASE + "/auth/login", json=payload, timeout=60,
                      headers={"User-Agent": "python-requests (integration test)", "x-client": "sdk"})
    hdr = {k: v for k, v in r.headers.items() if k.lower() in ("content-type", "server", "via", "x-cache", "www-authenticate")}
    out[label] = {"status": r.status_code, "reason": r.reason, "body": r.text[:300], "headers": hdr}
post({"api_key": key or ""}, "login_with_repo_key")
post({"api_key": "not-a-real-key"}, "control_login_with_invalid_key")
r = requests.get(BASE + "/docs", timeout=60)
out["control_get_docs"] = {"status": r.status_code, "content_type": r.headers.get("content-type", "")}
if out["key_has_surrounding_whitespace"]:
    post({"api_key": key.strip()}, "login_with_stripped_key")
print(json.dumps(out, indent=1))
