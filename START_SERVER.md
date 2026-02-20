# How to Start the RAG Assistant Server

## Quick Start

### Option 1: Using the Batch File (Easiest)
1. Double-click `start_server.bat` in the project folder
2. Wait for the server to start (you'll see "Running on http://127.0.0.1:5000/")
3. Open your browser and go to: **http://localhost:5000/**

### Option 2: Using PowerShell
1. Open PowerShell in the project folder
2. Run these commands:
   ```powershell
   .\venv311\Scripts\Activate.ps1
   python app.py
   ```
3. Wait for "Running on http://127.0.0.1:5000/" message
4. Open browser: **http://localhost:5000/**

## Troubleshooting

### If you see "Connection Refused"
- Wait 30-60 seconds after starting (embeddings model loads on first use)
- Check if port 5000 is already in use: `netstat -ano | findstr :5000`
- Kill existing Python processes: `taskkill /F /IM python.exe /T`

### If you see import errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### If documents aren't working
- Make sure you've uploaded documents first
- Check that files are in `data/uploads/` folder
- Verify `.env` file has `OPENAI_API_KEY` set

## Server Status Check

Test if server is running:
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/health"
```

Should return: `{"status": "healthy", "service": "RAG Assistant API"}`

## Default URL
- **Main App**: http://localhost:5000/
- **Health Check**: http://localhost:5000/api/health
- **API Info**: http://localhost:5000/api/info
