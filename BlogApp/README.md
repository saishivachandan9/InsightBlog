# BlogApp

A minimal Flask backend and a simple single-page frontend served from `static/`.

What I added
- `static/index.html` — frontend single-page app
- `static/style.css` — basic styling
- `static/app.js` — frontend JS that calls the Flask API: `/blogs` for CRUD
- Updated `app.py` root route to serve the frontend

How to run (locally, Windows PowerShell)

1) From the project folder:

```powershell
Set-Location -Path 'C:\Users\91814\Downloads\BlogApp (2)\BlogApp'
python -m pip install -r requirements.txt
python app.py
```

2) Open the frontend in your browser at:

```
http://127.0.0.1:5000/
```

API endpoints
- GET /blogs -> list of posts
- POST /blogs -> add post (JSON {title, content})
- PUT /blogs/<index> -> update post at index
- DELETE /blogs/<index> -> delete post at index

Run with Docker

```powershell
cd 'C:\Users\91814\Downloads\BlogApp (2)\BlogApp'
docker build -t blogapp:latest .
docker run --rm -p 5000:5000 blogapp:latest
```

Monitoring stack

The `Monitoring/docker-compose.yaml` contains Grafana, Loki and Promtail to collect `app.log`.

Troubleshooting
- If the browser cannot reach the app, ensure the process is running and port 5000 is not blocked by a firewall.
- Use `Get-Content -Path .\app.log -Tail 200 -Wait` to follow logs in PowerShell.

