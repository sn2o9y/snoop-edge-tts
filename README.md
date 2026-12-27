Snoop Recap Studio — Free Microsoft Edge TTS Backend
This tiny FastAPI server gives Snoop Recap Studio direct access to ALL Microsoft Edge Neural voices (including Burmese my-MM-ThihaNeural and my-MM-NilarNeural) returning real audio/mpeg (MP3).
Endpoints
GET / — Health check
GET /api/voices — Lists all Microsoft Edge Neural voices (Thiha & Nilar pinned at the top)
POST /api/tts — Body: { "text": "မင်္ဂလာပါ", "voice": "my-MM-ThihaNeural" } → returns audio/mpeg
Run Locally (PC / Termux)
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 7860
Then paste http://localhost:7860 into Snoop Recap Studio → 4. Voiceover → Free Edge TTS Backend URL.
Free Cloud Deploy (Recommended for Netlify)
Option A: Render.com (Free)
Upload these files to a GitHub repo.
On Render, choose New → Web Service, connect the repo.
Runtime: Docker (or Python with start command uvicorn app:app --host 0.0.0.0 --port $PORT).
Copy the generated URL (e.g. https://your-tts.onrender.com) and paste it into Snoop Recap Studio.
Option B: Hugging Face Spaces (Free)
Create a new Space → SDK: Docker.
Upload app.py, requirements.txt, Dockerfile.
Copy your Space direct URL and paste it into Snoop Recap Studio.# snoop-edge-tts
