# 安装与初始化

## 0. 前置

- Windows 10/11 + PowerShell；
- DSH Desktop（当前测试版本 `0.3.0-rc.2`；更高兼容版本也可尝试）；
- Python 3.12（通常随 DSH runtime 提供，无需另装）；
- 可选：Lean 4.35.0 + Mathlib v4.35.0，用于运行 `beta_pipeline` 的编译/类型检查。

本 release 不需要 npm install；插件使用 DSH 自带的 Node/Electron runtime。

## 1. 运行安装脚本

在解压后的 release 目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

默认 profile：

```text
%USERPROFILE%\.dsh\profiles\desktop
```

如果 DSH 安装在其他 profile：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Profile "D:\path\to\.dsh\profiles\desktop"
```

需要指定 Python 时：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Python "C:\path\python.exe"
```

脚本行为：

1. 修改 `plugin/cordis.patch.yml`：
   - `repo` → `<release>\content`
   - `python` → 选中的 Python
2. 修改 DSH profile 的 `package.json`：
   - dependencies 加 `@local/dsh-echo: link:<release>\plugin`
   - `dsh.profile.bundles` 加 `@local/dsh-echo`
   - 先备份原 `package.json` 为 `package.json.bak-<timestamp>`
3. 在 profile 的 `node_modules\@local\dsh-echo` 建立指向 release `plugin/` 的 junction。

如果已存在不同的 `@local/dsh-echo` 链接，默认会报错；确认要替换时加 `-Force`。

## 2. 重启 DSH 并验证插件

完全退出并重开 DSH Desktop（或开关一次 Echo 插件）。确认：

- 左侧栏出现 **Echo 平台**；
- 输入框上方出现 Echo 入口；
- 打开：
  ```text
  http://127.0.0.1:<当前 GUI 端口>/plugins/echo/
  ```

看到课程页、module 卡片和“想学点什么？”即安装成功。

## 3. Lean / Mathlib（可选，但编译与类型检查需要）

本 release 不包含 Lean/Mathlib（约 10.2 GB）。按官方渠道安装：

- elan：<https://github.com/leanprover/elan>
- Lean 4.35.0：<https://github.com/leanprover/lean4/releases/tag/v4.35.0>
- Mathlib：<https://github.com/leanprover-community/mathlib4>

版本基准：

```text
Lean    leanprover/lean4:v4.35.0
Mathlib v4.35.0 / 56a00585
```

准备一个能 `import Mathlib` 的 Lean 工程（需要 `lean-toolchain`、`lakefile.toml` / `lakefile.lean`，Mathlib 用 `rev = "v4.35.0"`）。然后执行：

```powershell
.\bootstrap-lean.ps1 -LeanProject "D:\path\munkres_lean" -Mathlib "D:\path\munkres_lean\.lake\packages\mathlib"
```

脚本会：

- 更新所有 beta pack manifest 的 `source` / `lean_project` / `lake`；
- 提示设置 `ECHO_MATHLIB` 和 `ECHO_LEAN_PROJECT` 环境变量。

不配置 Lean 也可以阅读已生成的课程、units 和讲义；但 `beta_pipeline.py compile/check-types/audit` 会失败。

## 4. DSH 初始化提示

新用户可以安装完插件后，打开一个 DSH 对话，把：

```text
DSH_INIT_PROMPT.md
```

中的提示词粘贴给 agent。agent 会检查 profile、插件链接、课程目录、Python 路径和（若已配置的）Lean/Mathlib 路径，并报告下一步。

## 5. 常用验证

```powershell
# 课程页
# 浏览器打开 /plugins/echo/

# 检查 Python 工具
python content\tools\beta_pipeline.py audit content\packs\validation\beta-trim

# 重新生成一个 pack 的 reader 产物
python content\tools\beta_pipeline.py preview content\packs\validation\beta-trim
python content\tools\beta_to_echo.py content\packs\validation\beta-trim

# 更新 catalog / roadmap
python content\tools\beta_catalog.py
```

## 6. 卸载

1. 从 DSH profile `package.json` 的 `dsh.profile.bundles` 和 `dependencies` 中移除 `@local/dsh-echo`；
2. 删除 `profile\node_modules\@local\dsh-echo` junction；
3. 删除本 release 目录；
4. 重启 DSH。

原 profile 的备份会保留为 `package.json.bak-*`。
