# ATAS Trading Indicators (Mac AI Dev + GitHub + Windows Auto-Deploy)

## 1. Windows 端（跑 ATAS X 的交易电脑）

### 首次准备
1. 安装 Git（如未安装）：
   ```powershell
   winget install --id Git.Git -e --source winget
   ```
2. 初始化并推送到你的 GitHub 私有仓库：
   ```powershell
   cd c:\Users\GMK\Documents\atas-trading
   git init
   git add .
   git commit -m "chore: init ATAS C# indicator workspace"
   git branch -M main
   git remote add origin https://github.com/你的用户名/atas-trading.git
   git push -u origin main
   ```

### 日常使用（自动拉取编译部署）
开一个 PowerShell 窗口挂着运行：
```powershell
powershell -ExecutionPolicy Bypass -File c:\Users\GMK\Documents\atas-trading\scripts\win_auto_sync.ps1
```
只要 Mac 端 `git push`，Windows 会在 10 秒内自动 `git pull` → `dotnet build` → 复制 `AtasCustomIndicators.dll` 到 `AppData\Roaming\ATAS X\Indicators\`。

---

## 2. Mac 端（连公司 VPN，使用公司 250 USD API 额度）

1. 安装 `.NET 10 SDK`（用于本地编译验证）：
   ```zsh
   brew install dotnet
   ```
2. 克隆私有仓库：
   ```zsh
   git clone https://github.com/你的用户名/atas-trading.git
   cd atas-trading
   ```
3. 配置公司内网接口环境变量，运行自动开发 + 编译修错脚本：
   ```zsh
   export OPENAI_BASE_URL="https://你的公司内网接口/v1"
   export OPENAI_API_KEY="你的公司Token"
   export OPENAI_MODEL="claude-3-7-sonnet-20250219"

   python3 scripts/mac_ai_dev.py DeltaDivergenceIndicator.cs "写一个基于Delta背离的入场信号指标"
   ```
   *(或者直接在 Mac 上用 Claude Code / Cline 打开这个目录写 `src/*.cs`，跑通 `dotnet build src/AtasIndicators.csproj -c Release` 后 `git push`。)*
