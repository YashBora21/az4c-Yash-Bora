# HR assistant demo

From the Level 4 project directory, run `python demo/server.py`, then open `http://127.0.0.1:8766`.

The app calls `assistant.qa.answer()` and displays the exact cited current handbook section. It loads local `.env` configuration on the server. Successful model outputs are cached in `.local/model-cache` using the evaluation runner's request key format. The interface labels recorded, live, and Python-only responses. No credential values are sent to the browser.
