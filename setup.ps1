# AutoResearch Copilot - Quick Setup Script

Write-Host "=================================" -ForegroundColor Cyan
Write-Host "AutoResearch Copilot - Setup" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "[1/4] Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env file" -ForegroundColor Green
    Write-Host ""
    Write-Host "IMPORTANT: Please edit .env and add your OPENAI_API_KEY" -ForegroundColor Red
    Write-Host "Open .env file and replace 'your-openai-api-key-here' with your actual key" -ForegroundColor Yellow
    Write-Host ""
    $response = Read-Host "Press Enter when you have added your API key, or type 'skip' to continue"
    if ($response -ne "skip") {
        Write-Host "Great! Continuing setup..." -ForegroundColor Green
    }
}
else {
    Write-Host "[1/4] .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "[2/4] Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "Python found: $pythonVersion" -ForegroundColor Green
}
else {
    Write-Host "Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[3/4] Project structure created" -ForegroundColor Green
Write-Host "   - Backend: ./backend/" -ForegroundColor Gray
Write-Host "   - Frontend: ./frontend/" -ForegroundColor Gray
Write-Host "   - Docker: ./docker-compose.yml" -ForegroundColor Gray

Write-Host ""
Write-Host "[4/4] Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "To run with Docker (recommended):" -ForegroundColor Cyan
Write-Host "   docker-compose up --build" -ForegroundColor White
Write-Host ""
Write-Host "To run locally:" -ForegroundColor Cyan
Write-Host "   Terminal 1 (Backend):" -ForegroundColor Gray
Write-Host "   cd backend" -ForegroundColor White
Write-Host "   python -m venv venv" -ForegroundColor White
Write-Host "   .\venv\Scripts\activate" -ForegroundColor White
Write-Host "   pip install -r requirements.txt" -ForegroundColor White
Write-Host "   python -m app.main" -ForegroundColor White
Write-Host ""
Write-Host "   Terminal 2 (Frontend):" -ForegroundColor Gray
Write-Host "   cd frontend" -ForegroundColor White
Write-Host "   pip install -r requirements.txt" -ForegroundColor White
Write-Host "   streamlit run streamlit_app.py" -ForegroundColor White
Write-Host ""
Write-Host "=================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the application at:" -ForegroundColor Yellow
Write-Host "   Frontend: http://localhost:8501" -ForegroundColor White
Write-Host "   Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
