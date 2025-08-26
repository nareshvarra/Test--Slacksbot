import os
import re
import requests
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv

load_dotenv()

FASTAPI_BASE_URL = os.getenv("FASTAPI_BASE_URL", "").rstrip("/")
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN")

if not (FASTAPI_BASE_URL and SLACK_BOT_TOKEN and SLACK_APP_TOKEN):
    raise SystemExit("Missing one of FASTAPI_BASE_URL, SLACK_BOT_TOKEN, SLACK_APP_TOKEN in .env")

app = App(token=SLACK_BOT_TOKEN)

def call_fastapi_ping():
    r = requests.get(f"{FASTAPI_BASE_URL}/ping", timeout=8)
    r.raise_for_status()
    return r.json()

def call_fastapi_sum(a: float, b: float):
    r = requests.post(f"{FASTAPI_BASE_URL}/sum", json={"a": a, "b": b}, timeout=8)
    r.raise_for_status()
    return r.json()

def call_fastapi_hello(name: str):
    r = requests.get(f"{FASTAPI_BASE_URL}/hello/{name}", timeout=8)
    r.raise_for_status()
    return r.json()

@app.event("app_mention")
def on_mention(body, say):
    """
    Usage in Slack:
      @fastapi-demo-bot hello
      @fastapi-demo-bot sum 2 3
      @fastapi-demo-bot ping
    """
    text = body.get("event", {}).get("text", "")
    # Remove the <@UXXXX> mention token(s)
    cleaned = " ".join([t for t in text.split() if not t.startswith("<@")]).strip().lower()

    try:
        if cleaned.startswith("ping"):
            data = call_fastapi_ping()
            say(f"FastAPI says: `{data}`")
        elif cleaned.startswith("hello"):
            data = call_fastapi_hello("there")
            say(data.get("greeting", "Hello!"))
        elif cleaned.startswith("sum"):
            # Extract numbers after 'sum'
            m = re.findall(r"-?\d+\.?\d*", cleaned)
            # First token might be "sum"; keep only numeric tokens
            nums = [float(n) for n in m]
            if len(nums) >= 2:
                data = call_fastapi_sum(nums[0], nums[1])
                say(f"{nums[0]} + {nums[1]} = *{data.get('sum')}*")
            else:
                say("Usage: `@bot sum 2 3`")
        else:
            say("Try: `@bot ping`, `@bot hello`, or `@bot sum 2 3`")
    except requests.RequestException as e:
        say(f"Could not reach FastAPI at `{FASTAPI_BASE_URL}`. Error: `{e}`")

if __name__ == "__main__":
    SocketModeHandler(app, SLACK_APP_TOKEN).start()
