Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "  SystemTeam Windows 一键部署脚本" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan

# 检查 Docker 是否已安装
Write-Host ""
Write-Host "[0/5] 检查 Docker 环境..." -ForegroundColor Green
$dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerCmd) {
    Write-Host "[ERROR] Docker 未安装！" -ForegroundColor Red
    Write-Host "请先安装 Docker Desktop：https://www.docker.com/products/docker-desktop/" -ForegroundColor Yellow
    Read-Host "按 Enter 键退出"
    exit 1
}

# 检查 Docker 是否运行
$dockerRunning = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Docker 服务未启动！" -ForegroundColor Red
    Write-Host "请启动 Docker Desktop 后再运行此脚本" -ForegroundColor Yellow
    Read-Host "按 Enter 键退出"
    exit 1
}
Write-Host "Docker 已就绪" -ForegroundColor Green

# 创建项目目录
Write-Host ""
Write-Host "[1/5] 创建项目目录..." -ForegroundColor Green
$projectDir = "C:\apps"
if (-not (Test-Path $projectDir)) {
    New-Item -ItemType Directory -Path $projectDir | Out-Null
}
Set-Location $projectDir

# 克隆项目代码
Write-Host ""
Write-Host "[2/5] 克隆项目代码..." -ForegroundColor Green
if (Test-Path "SystemTeam") {
    Remove-Item -Recurse -Force "SystemTeam"
}
git clone https://github.com/CCCNNN123/SystemTeam.git
Set-Location "SystemTeam"

# 创建环境变量文件
Write-Host ""
Write-Host "[3/5] 创建环境变量文件..." -ForegroundColor Green
$envLines = @(
    "# 智谱 AI API Key",
    "ZHIPUAI_API_KEY=your-zhipuai-api-key",
    "",
    "# 模型配置",
    "LLM_MODEL=glm-4-flash",
    "LLM_TEMPERATURE=0.5",
    "",
    "# LangSmith 配置（可选）",
    "LANGCHAIN_API_KEY=your-langchain-api-key",
    "LANGCHAIN_TRACING_V2=true",
    "LANGCHAIN_ENDPOINT=https://api.smith.langchain.com",
    "LANGCHAIN_PROJECT=SystemTeam"
)
$envLines | Out-File -FilePath ".env" -Encoding utf8

# 提示用户修改密钥
Write-Host "[提示] 请编辑 .env 文件填入您的 API 密钥" -ForegroundColor Yellow
Write-Host "       notepad C:\apps\SystemTeam\.env" -ForegroundColor Yellow
Write-Host ""
$skipBuild = Read-Host "是否已填写密钥？(Y/N)"
if ($skipBuild -ne "Y" -and $skipBuild -ne "y") {
    Write-Host "请先编辑 .env 文件，然后重新运行脚本" -ForegroundColor Yellow
    Write-Host "命令：notepad C:\apps\SystemTeam\.env" -ForegroundColor Yellow
    Read-Host "按 Enter 键退出"
    exit 0
}

# 构建并启动容器
Write-Host ""
Write-Host "[4/5] 构建并启动容器（首次可能需要几分钟）..." -ForegroundColor Green
docker compose build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
docker compose up -d

# 开放防火墙端口
Write-Host ""
Write-Host "[5/5] 开放防火墙端口..." -ForegroundColor Green
netsh advfirewall firewall add rule name="SystemTeam" dir=in action=allow protocol=TCP localport=8000

# 完成
Write-Host ""
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "  部署完成！" -ForegroundColor Green
Write-Host "" -ForegroundColor Cyan
Write-Host "  服务地址: http://123.207.79.243:8000" -ForegroundColor Cyan
Write-Host "  健康检查: http://123.207.79.243:8000/health" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "正在验证服务..." -ForegroundColor Yellow
Start-Sleep -Seconds 15
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
    Write-Host $response.Content -ForegroundColor Green
} catch {
    Write-Host "服务启动中，请稍后再试: http://123.207.79.243:8000/health" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "常用命令：" -ForegroundColor Yellow
Write-Host "  查看日志: docker logs systemteam -f" -ForegroundColor White
Write-Host "  查看状态: docker ps" -ForegroundColor White
Write-Host "  停止服务: docker compose down" -ForegroundColor White
Write-Host "  重启服务: docker compose restart" -ForegroundColor White