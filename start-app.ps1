# Script pour démarrer l'application modular-platform
Write-Host "🚀 Démarrage de l'application modular-platform..." -ForegroundColor Green

# Arrêter les autres conteneurs Docker pour libérer des ressources
Write-Host "📦 Arrêt des autres conteneurs Docker..." -ForegroundColor Yellow
wsl docker ps --format "{{.Names}}" | Select-String -NotMatch "modular" | ForEach-Object { wsl docker stop $_ }

# Démarrer l'application
Write-Host "▶️  Lancement des services..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'D:\cs challange\modular-platform'; wsl docker compose up"

Write-Host "⏳ Attente du démarrage complet (20 secondes)..." -ForegroundColor Yellow
Start-Sleep -Seconds 20

Write-Host "`n✅ Application démarrée!" -ForegroundColor Green
Write-Host "`n📍 URLs accessibles :" -ForegroundColor Cyan
Write-Host "   - Frontend  : http://localhost:5173" -ForegroundColor White
Write-Host "   - Backend   : http://localhost:8000" -ForegroundColor White
Write-Host "   - Admin     : http://localhost:8000/admin" -ForegroundColor White
Write-Host "`n🔑 Identifiants admin :" -ForegroundColor Cyan
Write-Host "   - Username  : admin" -ForegroundColor White
Write-Host "   - Password  : admin123" -ForegroundColor White
Write-Host "`n⚠️  IMPORTANT : Ne fermez PAS la fenêtre qui s'est ouverte!" -ForegroundColor Red
