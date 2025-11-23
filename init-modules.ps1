# Initialize modules in the database
# This script populates the marketplace with sample modules

Write-Host "Initializing modules..." -ForegroundColor Cyan
Write-Host ""

# Go to project root
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Check if docker compose is available (via WSL or native)
$dockerCmd = $null
$useWSL = $false

if (Get-Command "wsl" -ErrorAction SilentlyContinue) {
    Write-Host "Checking Docker via WSL..." -ForegroundColor Yellow
    $wslDockerCheck = wsl docker --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        $dockerCmd = "wsl docker"
        $useWSL = $true
        Write-Host "Using Docker via WSL" -ForegroundColor Green
    }
}

if (-not $dockerCmd) {
    if (Get-Command "docker" -ErrorAction SilentlyContinue) {
        $dockerCmd = "docker"
    } elseif (Test-Path ".\docker.exe") {
        $dockerCmd = ".\docker.exe"
    }
}

if ($dockerCmd) {
    Write-Host "Using Docker to initialize modules..." -ForegroundColor Yellow
    
    # Check if containers are running
    if ($useWSL) {
        $containerCheck = wsl docker ps --filter "name=modular-platform-backend" --format "{{.Names}}"
    } else {
        $containerCheck = & $dockerCmd ps --filter "name=modular-platform-backend" --format "{{.Names}}"
    }
    
    if ($containerCheck) {
        Write-Host "Backend container found, initializing modules..." -ForegroundColor Green
        if ($useWSL) {
            wsl docker compose -f docker-compose.dev.yml exec -T backend python init_modules.py
        } else {
            & $dockerCmd compose -f docker-compose.dev.yml exec -T backend python init_modules.py
        }
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "Modules initialized successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "You can now access the marketplace at: http://localhost:5173/marketplace" -ForegroundColor Cyan
            Write-Host "Debug endpoint: http://localhost:8000/api/modules/marketplace/debug/" -ForegroundColor Cyan
        } else {
            Write-Host ""
            Write-Host "Failed to initialize modules" -ForegroundColor Red
            if ($useWSL) {
                Write-Host "Make sure the backend container is running: wsl docker compose -f docker-compose.dev.yml up -d" -ForegroundColor Yellow
            } else {
                Write-Host "Make sure the backend container is running: docker compose -f docker-compose.dev.yml up -d" -ForegroundColor Yellow
            }
            exit 1
        }
    } else {
        Write-Host "Backend container not found. Starting services..." -ForegroundColor Yellow
        if ($useWSL) {
            wsl docker compose -f docker-compose.dev.yml up -d backend
        } else {
            & $dockerCmd compose -f docker-compose.dev.yml up -d backend
        }
        
        Write-Host "Waiting for backend to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
        
        Write-Host "Initializing modules..." -ForegroundColor Yellow
        if ($useWSL) {
            wsl docker compose -f docker-compose.dev.yml exec -T backend python init_modules.py
        } else {
            & $dockerCmd compose -f docker-compose.dev.yml exec -T backend python init_modules.py
        }
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "Modules initialized successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "You can now access the marketplace at: http://localhost:5173/marketplace" -ForegroundColor Cyan
        } else {
            Write-Host ""
            Write-Host "Failed to initialize modules" -ForegroundColor Red
            exit 1
        }
    }
} else {
    Write-Host "Docker not found, trying local Python..." -ForegroundColor Yellow
    
    if (-not (Test-Path "manage.py")) {
        Set-Location backend
    }
    
    try {
        python init_modules.py
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "Modules initialized successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "You can now access the marketplace at: http://localhost:5173/marketplace" -ForegroundColor Cyan
        } else {
            Write-Host ""
            Write-Host "Failed to initialize modules" -ForegroundColor Red
            exit 1
        }
    } catch {
        Write-Host ""
        Write-Host "Error: $_" -ForegroundColor Red
        Write-Host ""
        Write-Host "Please ensure either Docker or Python is installed and accessible." -ForegroundColor Yellow
        exit 1
    }
}
