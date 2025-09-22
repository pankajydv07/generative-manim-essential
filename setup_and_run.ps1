# Generative Manim Essential - Setup and Run Script
# This script creates a virtual environment, installs dependencies, and runs the API server

Write-Host "🎬 Generative Manim Essential - Setup & Run" -ForegroundColor Green
Write-Host "===========================================" -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ first." -ForegroundColor Red
    exit 1
}

# Navigate to the project directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✅ Virtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "🔄 Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to activate virtual environment" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Virtual environment activated" -ForegroundColor Green

# Upgrade pip
Write-Host "⬆️ Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install dependencies
Write-Host "📚 Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "⚠️ .env file not found. Creating from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "📝 Please edit .env file and add your NEBIUS_API_KEY" -ForegroundColor Cyan
    Write-Host "   Get your API key from: https://studio.nebius.com/" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "⏸️ Press any key after setting up your .env file to continue..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

# Verify environment setup
Write-Host "🔍 Verifying environment setup..." -ForegroundColor Yellow

# Check if required packages are installed
$packages = @("flask", "openai", "manim", "python-dotenv")
$missingPackages = @()

foreach ($package in $packages) {
    try {
        python -c "import $package" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✅ $package" -ForegroundColor Green
        } else {
            $missingPackages += $package
        }
    } catch {
        $missingPackages += $package
    }
}

if ($missingPackages.Count -gt 0) {
    Write-Host "❌ Missing packages: $($missingPackages -join ', ')" -ForegroundColor Red
    Write-Host "🔄 Retrying installation..." -ForegroundColor Yellow
    pip install -r requirements.txt --force-reinstall
}

# Check FFmpeg (required for video processing)
try {
    ffmpeg -version 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✅ FFmpeg found" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️ FFmpeg not found. Video rendering may fail." -ForegroundColor Yellow
        Write-Host "     Install from: https://ffmpeg.org/download.html" -ForegroundColor Cyan
    }
} catch {
    Write-Host "  ⚠️ FFmpeg not found. Video rendering may fail." -ForegroundColor Yellow
    Write-Host "     Install from: https://ffmpeg.org/download.html" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "🚀 Starting Generative Manim API Server..." -ForegroundColor Green
Write-Host "🌐 Server will be available at: http://127.0.0.1:8080" -ForegroundColor Cyan
Write-Host "📚 API Documentation: http://127.0.0.1:8080/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 Using Qwen/Qwen3-Coder-480B-A35B-Instruct model via Nebius API" -ForegroundColor Magenta
Write-Host ""

# Start the server
try {
    python run.py
} catch {
    Write-Host "❌ Server failed to start. Check your .env configuration." -ForegroundColor Red
    Write-Host "📋 Make sure you have set NEBIUS_API_KEY in your .env file" -ForegroundColor Yellow
    exit 1
}