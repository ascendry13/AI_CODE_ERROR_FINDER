"""Simple entry point: loads .env, checks LLM_API_KEY, opens browser, and starts uvicorn."""

import os
import sys
import threading
import webbrowser

from dotenv import load_dotenv
import uvicorn

from app.security import is_api_key_configured


def main() -> None:
    load_dotenv()
    if not is_api_key_configured(os.environ.get("LLM_API_KEY")):
        print("Error: LLM_API_KEY is missing in .env. Get a key at https://aistudio.google.com/apikey")
        sys.exit(1)

    url = "http://127.0.0.1:8001"
    threading.Timer(1.2, webbrowser.open, args=[url]).start()
    uvicorn.run("app.main:app", host="127.0.0.1", port=8001)


if __name__ == "__main__":
    main()
