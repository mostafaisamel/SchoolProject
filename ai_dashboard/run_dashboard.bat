@echo off
cd /d C:\Mostafa\Work\ElRaedWEB
call .venv\Scripts\activate.bat
cd ai_dashboard

streamlit run 03_streamlit_dashboard.py ^
  --server.port 8501 ^
  --server.headless true ^
  --server.enableCORS false ^
  --server.enableXsrfProtection false ^
  --server.enableWebsocketCompression false ^
  --server.address 0.0.0.0 ^
  --server.runOnSave false ^
  --browser.serverAddress 192.168.1.121 ^
  --browser.gatherUsageStats false
