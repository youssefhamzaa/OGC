# Test Marketplace - Quick Check

Write-Host "Testing Modular Platform Marketplace..." -ForegroundColor Cyan
Write-Host ""

# Test 1: Backend API
Write-Host "[1/3] Testing Backend API..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/modules/marketplace/debug/" -Method Get
    Write-Host "  Backend is responding" -ForegroundColor Green
    Write-Host "  Total modules: $($response.total_modules)" -ForegroundColor White
    Write-Host "  Active modules: $($response.active_modules)" -ForegroundColor White
} catch {
    Write-Host "  Backend API error: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 2: Marketplace endpoint
Write-Host "[2/3] Testing Marketplace endpoint..." -ForegroundColor Yellow
try {
    $marketplace = Invoke-RestMethod -Uri "http://localhost:8000/api/modules/marketplace/" -Method Get
    Write-Host "  Marketplace endpoint responding" -ForegroundColor Green
    Write-Host "  Modules returned: $($marketplace.count)" -ForegroundColor White
    
    if ($marketplace.results) {
        Write-Host ""
        Write-Host "  Available modules:" -ForegroundColor Cyan
        foreach ($module in $marketplace.results | Select-Object -First 3) {
            Write-Host "    - $($module.name) - $($module.price_monthly) TND/month" -ForegroundColor White
        }
    }
} catch {
    Write-Host "  Marketplace endpoint error: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Test 3: Frontend
Write-Host "[3/3] Testing Frontend..." -ForegroundColor Yellow
try {
    $frontendResponse = Invoke-WebRequest -Uri "http://localhost:5173/marketplace" -UseBasicParsing -TimeoutSec 5
    if ($frontendResponse.StatusCode -eq 200) {
        Write-Host "  Frontend is responding" -ForegroundColor Green
    }
} catch {
    Write-Host "  Frontend might not be ready yet" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Summary:" -ForegroundColor White
Write-Host "  Backend: Working" -ForegroundColor Green
Write-Host "  API: Returning $($marketplace.count) modules" -ForegroundColor Green
Write-Host "  Frontend: Visit http://localhost:5173/marketplace" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "If modules do not appear in browser:" -ForegroundColor Yellow
Write-Host "  1. Hard refresh with Ctrl+Shift+R" -ForegroundColor White
Write-Host "  2. Check browser console with F12" -ForegroundColor White
Write-Host "  3. Check Network tab for API calls" -ForegroundColor White
