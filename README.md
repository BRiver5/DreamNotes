# DreamNotes: Sleep & Cycle Tracker

## Run the app
```
cd app
npm install
npx expo start
```
Open in Expo Go (SDK 54) or a custom dev client. The app stores everything on-device (`AsyncStorage`) — no server needs to be running for it to work. All CRUD and stats (streaks, averages, trends) run locally.

## Backend (optional, not required by the app)
A FastAPI + SQLAlchemy + SQLite backend exists in `backend/` implementing the same data model and endpoints, kept as a separate, fully working reference implementation. The shipped app does not call it.
```
cd backend
python -m venv venv
./venv/Scripts/pip install -r requirements.txt
./venv/Scripts/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```
