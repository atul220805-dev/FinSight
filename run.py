import getpass
import os
import uvicorn

if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        key = getpass.getpass("Paste Gemini API key (hidden), or press Enter for offline mode: ").strip()
        if key:
            os.environ["GEMINI_API_KEY"] = key
    print("Open http://127.0.0.1:8000 after startup.")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
