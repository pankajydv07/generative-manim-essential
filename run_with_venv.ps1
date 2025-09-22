# Generative Manim Essential - Virtual Environment Setup Script
# This PowerShell script creates a virtual environment and runs the server

param(
    [switch]$Install,
    [switch]$Run,
    [switch]$Clean,
    [switch]$Help
)

function Show-Help {
    Write-Host "🎨 Generative Manim Essential - Virtual Environment Manager" -ForegroundColor Cyan
    Write-Host "=" * 70
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Green
    Write-Host "  .\run_with_venv.ps1 -Install    # Create venv and install dependencies" -ForegroundColor Yellow
    Write-Host "  .\run_with_venv.ps1 -Run        # Activate venv and run server" -ForegroundColor Yellow
    Write-Host "  .\run_with_venv.ps1 -Clean      # Remove virtual environment" -ForegroundColor Yellow
    Write-Host "  .\run_with_venv.ps1 -Help       # Show this help" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Examples:" -ForegroundColor Green
    Write-Host "  # Full setup and run:"
    Write-Host "  .\run_with_venv.ps1 -Install" -ForegroundColor Gray
    Write-Host "  .\run_with_venv.ps1 -Run" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  # Quick setup and run:"
    Write-Host "  python setup_venv.py" -ForegroundColor Gray
}

function Test-Python {
    try {
        $version = python --version 2>$null
        if ($version) {
            Write-Host "✅ Python found: $version" -ForegroundColor Green
            return $true
        }
    }
    catch {
        Write-Host "❌ Python not found. Please install Python 3.8 or higher." -ForegroundColor Red
        Write-Host "💡 Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
        return $false
    }
    return $false
}

function New-VirtualEnvironment {
    Write-Host "🔨 Creating virtual environment..." -ForegroundColor Cyan
    
    if (Test-Path "venv") {
        Write-Host "📁 Virtual environment already exists" -ForegroundColor Yellow
        return $true
    }
    
    try {
        python -m venv venv
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Virtual environment created successfully" -ForegroundColor Green
            return $true
        }
        else {
            Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
            return $false
        }
    }
    catch {
        Write-Host "❌ Error creating virtual environment: $_" -ForegroundColor Red
        return $false
    }
}

function Install-Dependencies {
    Write-Host "📦 Installing dependencies..." -ForegroundColor Cyan
    
    # Activate virtual environment
    if (Test-Path "venv\Scripts\Activate.ps1") {
        try {
            & "venv\Scripts\Activate.ps1"
            Write-Host "✅ Virtual environment activated" -ForegroundColor Green
        }
        catch {
            Write-Host "❌ Failed to activate virtual environment" -ForegroundColor Red
            return $false
        }
    }
    else {
        Write-Host "❌ Virtual environment activation script not found" -ForegroundColor Red
        return $false
    }
    
    # Upgrade pip
    Write-Host "⬆️  Upgrading pip..." -ForegroundColor Cyan
    python -m pip install --upgrade pip
    
    # Install requirements
    if (Test-Path "requirements.txt") {
        Write-Host "📋 Installing from requirements.txt..." -ForegroundColor Cyan
        pip install -r requirements.txt
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
            return $true
        }
        else {
            Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
            return $false
        }
    }
    else {
        Write-Host "❌ requirements.txt not found" -ForegroundColor Red
        return $false
    }
}

function Test-Environment {
    Write-Host "🔍 Checking environment setup..." -ForegroundColor Cyan
    
    # Check .env file
    if (-not (Test-Path ".env")) {
        if (Test-Path ".env.example") {
            Write-Host "📋 Creating .env file from .env.example..." -ForegroundColor Yellow
            Copy-Item ".env.example" ".env"
            Write-Host "✅ .env file created" -ForegroundColor Green
            Write-Host "⚠️  Please edit .env and add your API keys!" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "🔑 Required API Keys:" -ForegroundColor Cyan
            Write-Host "   - OpenAI: https://platform.openai.com/api-keys" -ForegroundColor Gray
            Write-Host "   - Anthropic: https://console.anthropic.com/" -ForegroundColor Gray
            return $false
        }
        else {
            Write-Host "❌ No .env.example file found" -ForegroundColor Red
            return $false
        }
    }
    else {
        Write-Host "✅ .env file exists" -ForegroundColor Green
    }
    
    # Test Manim installation
    Write-Host "🎬 Testing Manim installation..." -ForegroundColor Cyan
    try {
        $result = python -c "import manim; print('✅ Manim version:', manim.__version__)" 2>$null
        if ($result) {
            Write-Host $result -ForegroundColor Green
        }
        else {
            Write-Host "⚠️  Manim test failed, but continuing..." -ForegroundColor Yellow
        }
    }
    catch {
        Write-Host "⚠️  Could not test Manim installation" -ForegroundColor Yellow
    }
    
    return $true
}

function Start-Server {
    Write-Host "🚀 Starting Generative Manim server..." -ForegroundColor Cyan
    Write-Host "📍 Server will be available at: http://127.0.0.1:8080" -ForegroundColor Green
    Write-Host "⏹️  Press Ctrl+C to stop the server" -ForegroundColor Yellow
    Write-Host ""
    
    # Activate virtual environment
    if (Test-Path "venv\Scripts\Activate.ps1") {
        & "venv\Scripts\Activate.ps1"
    }
    
    try {
        python run.py
    }
    catch {
        Write-Host "❌ Server failed to start: $_" -ForegroundColor Red
    }
}

function Remove-VirtualEnvironment {
    Write-Host "🗑️  Removing virtual environment..." -ForegroundColor Cyan
    
    if (Test-Path "venv") {
        try {
            Remove-Item -Recurse -Force "venv"
            Write-Host "✅ Virtual environment removed" -ForegroundColor Green
        }
        catch {
            Write-Host "❌ Failed to remove virtual environment: $_" -ForegroundColor Red
        }
    }
    else {
        Write-Host "📁 No virtual environment found" -ForegroundColor Yellow
    }
}

# Main execution
if ($Help) {
    Show-Help
    exit 0
}

Write-Host "🎨 Generative Manim Essential - Virtual Environment Manager" -ForegroundColor Cyan
Write-Host "=" * 70

# Check if Python is available
if (-not (Test-Python)) {
    exit 1
}

if ($Clean) {
    Remove-VirtualEnvironment
    exit 0
}

if ($Install) {
    Write-Host ""
    Write-Host "📦 Installation Mode" -ForegroundColor Yellow
    Write-Host "-" * 30
    
    if (-not (New-VirtualEnvironment)) {
        exit 1
    }
    
    if (-not (Install-Dependencies)) {
        exit 1
    }
    
    if (-not (Test-Environment)) {
        Write-Host ""
        Write-Host "⚠️  Setup incomplete - please configure .env file" -ForegroundColor Yellow
        exit 0
    }
    
    Write-Host ""
    Write-Host "🎉 Installation complete!" -ForegroundColor Green
    Write-Host "💡 Run with: .\run_with_venv.ps1 -Run" -ForegroundColor Cyan
    exit 0
}

if ($Run) {
    Write-Host ""
    Write-Host "🚀 Run Mode" -ForegroundColor Yellow
    Write-Host "-" * 30
    
    if (-not (Test-Path "venv")) {
        Write-Host "❌ Virtual environment not found" -ForegroundColor Red
        Write-Host "💡 Run: .\run_with_venv.ps1 -Install" -ForegroundColor Yellow
        exit 1
    }
    
    if (-not (Test-Environment)) {
        Write-Host "❌ Environment not properly configured" -ForegroundColor Red
        exit 1
    }
    
    Start-Server
    exit 0
}

# Default behavior - show help
Write-Host ""
Write-Host "⚠️  No action specified" -ForegroundColor Yellow
Show-Help