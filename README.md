# vibecheck

Check the vibe of your GitHub. A small Flask backend scrapes and analyzes a GitHub profile, then generates a "roast" (brutal, hype, or balanced) based on what it finds. Static HTML frontend calls the backend API.

## Structure
- `backend/` — Flask API (`app.py`, `scraper.py`, `analyzer.py`, `roaster.py`)
- `frontend/` — static HTML frontend

## Running locally
```bash
cd backend
pip install -r requirements.txt
python app.py
```
Then open `frontend/index.html`.
