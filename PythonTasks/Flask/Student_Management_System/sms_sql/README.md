# Run
1. In MySQL: `CREATE DATABASE student_db;`
2. `pip install -r requirements.txt`
3. If your MySQL login is not root/root, set `DATABASE_URL` (see server.py).
4. Terminal 1: `uvicorn server:app --reload --port 8000`
5. Terminal 2: `python app.py`, then open http://localhost:5001
