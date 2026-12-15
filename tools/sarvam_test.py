"""Minimal Sarvam AI chat completion test using SARVAM_API_KEY from env / .env."""
import os
import pathlib
from sarvamai import SarvamAI

env_path = pathlib.Path(__file__).resolve().parents[1] / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

api_key = os.environ.get("SARVAM_API_KEY", "").strip()
if not api_key:
    raise SystemExit("SARVAM_API_KEY is missing. Paste your key into .env and re-run.")

client = SarvamAI(api_subscription_key=api_key)
response = client.chat.completions(
    model="sarvam-105b-conversations",
    messages=[{"role": "user", "content": "Say hello in one short Hindi/Hinglish line."}],
)
print(response.choices[0].message.content)
