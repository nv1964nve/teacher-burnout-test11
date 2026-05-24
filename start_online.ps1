# Запуск теста в интернете через Cloudflare Tunnel
# Запускайте от имени обычного пользователя в PowerShell:
#   cd C:\Users\nv202\teacher-burnout-test
#   .\start_online.ps1

$Root = $PSScriptRoot
$Cloudflared = Join-Path $Root "tools\cloudflared.exe"

if (-not (Test-Path $Cloudflared)) {
    New-Item -ItemType Directory -Force -Path (Join-Path $Root "tools") | Out-Null
    Write-Host "Скачивание cloudflared..."
    Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" `
        -OutFile $Cloudflared -UseBasicParsing
}

Write-Host "Запуск веб-сервера на порту 5000..."
Start-Process -FilePath "py" -ArgumentList "web_app.py" -WorkingDirectory $Root -WindowStyle Minimized

Start-Sleep -Seconds 2

Write-Host "Создание публичной ссылки (Cloudflare)..."
Write-Host "Скопируйте URL вида https://....trycloudflare.com из вывода ниже."
Write-Host ""
Write-Host "Участник:  https://ВАША-ССЫЛКА/"
Write-Host "Админ:     https://ВАША-ССЫЛКА/admin/login  (пароль: admin123)"
Write-Host ""
Write-Host "В локальной сети (Wi‑Fi): http://192.168.1.52:5000/ (IP может отличаться)"
Write-Host ""

& $Cloudflared tunnel --url http://127.0.0.1:5000 --protocol http2
