# ATAS Trading Indicators

极简工作流：**Mac 端开发并编译验证后 `git push` → Windows 端自动监控 GitHub 变化、拉取、编译并部署到 ATAS X。**

---

## 1. Mac 端（写代码 + 编译验证 + 推送）

1. 安装 `.NET 10 SDK`（用于本地编译检查）：
   ```zsh
   brew install dotnet
   ```
2. 克隆仓库（仓库内设置仅本地生效的用户名/邮箱，不影响工作 Git）：
   ```zsh
   git clone https://github.com/milesrestart/atas-trading.git
   cd atas-trading
   git config user.name "milesrestart"
   git config user.email "你的GitHub邮箱"
   ```
3. 在 `src/` 下开发或修改 `.cs` 指标，确认本地编译通过后推送：
   ```zsh
   dotnet build src/AtasIndicators.csproj -c Release
   git add src/
   git commit -m "feat: update indicator"
   git push
   ```

---

## 2. Windows 端（自动监控、编译、部署到 ATAS X）

在当前电脑开一个 PowerShell 窗口挂着运行：
```powershell
cd c:\Users\GMK\Documents\atas-trading
powershell -ExecutionPolicy Bypass -File .\scripts\win_auto_sync.ps1
```

脚本每 10 秒检查一次 GitHub 更新：
1. 检测到 Mac 端有新提交 → 自动 `git pull`
2. 自动执行 `dotnet build src/AtasIndicators.csproj -c Release`
3. 自动把生成的 `AtasCustomIndicators.dll` 复制到 `AppData\Roaming\ATAS X\Indicators\`
4. 在 ATAS X 图表里刷新指标即可使用。
