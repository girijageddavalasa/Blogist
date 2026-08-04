BACKEND
cd C:\DLGM\sre\Blogist\BlogistGG\backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload


FRONTEND
cd C:\DLGM\sre\Blogist\BlogistGG\frontend
npm run dev