# Windows quick start

1. Extract the ZIP. Open the extracted `PAUSE-DETECTTION` folder in VS Code (the folder containing `backend`, `frontend`, `extension`, and this file).
2. Open two PowerShell terminals.
3. Backend terminal: `cd backend`; `py -m venv .venv`; `.\.venv\Scripts\Activate.ps1`; `pip install -r requirements.txt`; `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.
4. Frontend terminal: `cd frontend`; `npm install`; `npm run dev`.
5. Visit `http://127.0.0.1:5173/`.
6. Run `pytest -q` in backend and `npm run lint` plus `npm run build` in frontend.

Do not type the PowerShell prompt itself. Type only the command after `>`.
