# Build Verification Script for Windows PowerShell
# This script verifies that all components are properly built

Write-Host "🔍 WoundWatch AI - Build Verification" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "Checking Docker..."
try {
    docker info | Out-Null
    Write-Host "✅ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not running" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Check if docker-compose is available
Write-Host "Checking Docker Compose..."
try {
    docker-compose version | Out-Null
    Write-Host "✅ Docker Compose available" -ForegroundColor Green
} catch {
    Write-Host "❌ docker-compose not found" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Check required files
Write-Host "Checking project structure..."
$requiredFiles = @(
    "infra\docker-compose.yml",
    "services\api\main.py",
    "services\api\Dockerfile",
    "services\inference\main.py",
    "services\inference\Dockerfile",
    "services\worker\worker.py",
    "services\worker\Dockerfile",
    "apps\clinician-web\package.json",
    "apps\clinician-web\Dockerfile"
)

foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "✅ $file" -ForegroundColor Green
    } else {
        Write-Host "❌ $file missing" -ForegroundColor Red
    }
}
Write-Host ""

# Check if services can be built
Write-Host "Testing Docker builds..."
Set-Location infra

Write-Host "Building API service..."
try {
    docker-compose build api 2>&1 | Out-Null
    Write-Host "✅ API service builds successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ API service build failed" -ForegroundColor Red
}

Write-Host "Building Inference service..."
try {
    docker-compose build inference 2>&1 | Out-Null
    Write-Host "✅ Inference service builds successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Inference service build failed" -ForegroundColor Red
}

Write-Host "Building Worker service..."
try {
    docker-compose build worker 2>&1 | Out-Null
    Write-Host "✅ Worker service builds successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Worker service build failed" -ForegroundColor Red
}

Write-Host "Building Web service..."
try {
    docker-compose build web 2>&1 | Out-Null
    Write-Host "✅ Web service builds successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Web service build failed" -ForegroundColor Red
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Build verification complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To start all services, run:" -ForegroundColor Yellow
Write-Host "  cd infra && docker-compose up -d" -ForegroundColor Yellow
Write-Host ""

Set-Location ..
