<p align="center">
  <h1 align="center">🛡️ ProfilePilot</h1>
  <p align="center">
    <strong>轻量级浏览器配置文件智能管理与隔离引擎 CLI</strong><br>
    Lightweight Browser Profile Intelligent Management & Isolation Engine CLI
  </p>
  <p align="center">
    <a href="#-简体中文">简体中文</a> ·
    <a href="#-繁體中文">繁體中文</a> ·
    <a href="#-english">English</a>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
    <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
    <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Cross Platform">
  </p>
</p>

---

<a id="-简体中文"></a>

## 🎉 项目介绍

**ProfilePilot** 是一款轻量级的浏览器配置文件智能管理与隔离引擎，专为开发者、测试工程师和隐私敏感用户设计。

### 🔥 解决的核心痛点

- **多账号隔离困境**：在同一浏览器中频繁切换不同账号（开发/测试/个人），Cookie和Session互相干扰
- **指纹追踪风险**：同一浏览器指纹被跨站追踪，隐私泄露严重
- **配置文件管理混乱**：手动管理浏览器配置文件繁琐易错，缺乏统一管理工具
- **批量测试效率低**：需要同时启动多个隔离的浏览器环境进行测试，手动操作效率极低

### ✨ 自研差异化亮点

- **🚫 零外部依赖**：纯Python标准库实现，无需安装任何第三方包，开箱即用
- **🎯 智能指纹随机化**：覆盖UA、分辨率、时区、语言、WebGL、Canvas等12+维度指纹维度
- **🖥️ TUI交互式仪表盘**：基于curses的终端图形界面，实时监控所有配置文件状态
- **🔍 SQLite完整性检测**：自动检测配置文件数据库损坏，支持一键修复
- **⚡ 批量操作引擎**：支持批量创建/删除/启动配置文件，大幅提升测试效率

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **多浏览器支持** | 支持 **Chrome**、**Edge**、**Firefox**、**Brave** 四大主流浏览器，自动检测系统已安装浏览器 |
| 🛡️ **配置文件隔离** | 每个配置文件拥有独立的Cookie、缓存、扩展、书签，完全隔离互不干扰 |
| 🎭 **指纹随机化** | 12+维度指纹随机化：User-Agent、屏幕分辨率、时区、语言偏好、WebGL渲染器、Canvas种子、字体列表、硬件并发数、设备内存等 |
| 🏥 **健康检查** | 自动检测配置文件大小、SQLite数据库完整性、过期配置文件，支持一键清理 |
| 📊 **统计分析** | 配置文件总数、浏览器类型分布、磁盘占用排行、使用频率统计 |
| 🖥️ **TUI仪表盘** | 交互式终端图形界面，快捷键操作，实时搜索过滤 |
| 📦 **批量操作** | 批量创建/删除/启动配置文件，支持自定义前缀和数量 |
| 📤 **多格式导出** | 支持JSON和CSV格式导出配置文件列表和详情 |
| 🚀 **一键启动** | 使用浏览器原生参数启动隔离配置文件，支持自定义URL |
| 🔧 **跨平台兼容** | 完美支持Windows、macOS、Linux三大平台 |

---

## 🚀 快速开始

### 环境要求

- **Python** 3.8 或更高版本
- **操作系统**：Windows 10+ / macOS 10.15+ / Ubuntu 20.04+ 或其他主流Linux发行版
- **浏览器**（可选）：Chrome、Edge、Firefox、Brave（自动检测已安装浏览器）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot

# 安装（开发模式）
pip install -e .

# 或者直接运行（无需安装）
python -m profilepilot --help
```

### 快速上手

```bash
# 1. 初始化配置
profilepilot init

# 2. 创建一个Chrome配置文件
profilepilot create work-chrome --browser chrome

# 3. 创建一个带随机指纹的Firefox配置文件
profilepilot create test-firefox --browser firefox --fingerprint

# 4. 列出所有配置文件
profilepilot list

# 5. 启动配置文件
profilepilot launch work-chrome --url https://github.com

# 6. 打开TUI交互式仪表盘
profilepilot dashboard
```

---

## 📖 详细使用指南

### 配置文件管理

```bash
# 创建配置文件（支持 --browser chrome|edge|firefox|brave）
profilepilot create my-profile --browser chrome

# 创建带指纹随机化的配置文件
profilepilot create stealth-profile --browser chrome --fingerprint

# 删除配置文件（安全删除，需确认）
profilepilot delete my-profile

# 强制删除（跳过确认）
profilepilot delete my-profile --force

# 克隆配置文件（完整复制所有数据）
profilepilot clone my-profile my-profile-copy

# 列出所有配置文件（表格/JSON/CSV格式）
profilepilot list --format table
profilepilot list --format json
profilepilot list --browser chrome --sort size
```

### 指纹管理

```bash
# 为配置文件生成随机指纹
profilepilot fingerprint my-profile

# 查看当前指纹信息
profilepilot fingerprint my-profile --show
```

### 健康检查与清理

```bash
# 运行全面健康检查
profilepilot health

# 检查指定配置文件
profilepilot health --name my-profile

# 自动修复问题
profilepilot health --fix

# 清理30天未使用的配置文件（预览模式）
profilepilot cleanup --days 30 --dry-run

# 实际执行清理
profilepilot cleanup --days 30
```

### 批量操作

```bash
# 批量创建5个Chrome配置文件
profilepilot batch create 5 --browser chrome --prefix test

# 批量创建带指纹的配置文件
profilepilot batch create 10 --browser chrome --prefix account --fingerprint

# 批量删除匹配前缀的配置文件
profilepilot batch delete --prefix test
```

### 统计与导出

```bash
# 查看统计信息
profilepilot stats

# 导出为JSON
profilepilot export --format json --output profiles.json

# 导出为CSV
profilepilot export --format csv --output profiles.csv
```

### TUI仪表盘

```bash
# 启动交互式仪表盘
profilepilot dashboard

# 快捷键说明：
# ↑/↓    上下选择
# Enter   启动选中配置文件
# d       删除选中配置文件
# n       创建新配置文件
# r       刷新列表
# /       搜索过滤
# q       退出
```

---

## 💡 设计思路与迭代规划

### 设计理念

ProfilePilot遵循**"轻量、隔离、智能"**三大设计原则：

1. **轻量化**：零外部依赖，纯Python标准库实现，安装即用，不增加系统负担
2. **强隔离**：每个配置文件完全独立，Cookie/缓存/扩展/指纹全面隔离
3. **智能化**：自动检测浏览器、自动健康检查、智能指纹生成、批量自动化操作

### 技术选型

| 技术 | 选型原因 |
|------|----------|
| Python 3.8+ | 跨平台兼容性好，标准库丰富，开发效率高 |
| argparse | 标准库CLI框架，无额外依赖 |
| curses | 标准库TUI框架，原生终端图形界面 |
| sqlite3 | 标准库数据库模块，用于健康检查 |
| subprocess | 标准库进程管理，用于启动浏览器 |

### 后续迭代计划

- [ ] 🔗 **代理绑定**：为每个配置文件绑定独立代理（HTTP/SOCKS5）
- [ ] 📸 **自动化截图**：配置文件启动后自动截图存档
- [ ] 🔄 **配置文件同步**：支持跨设备配置文件同步
- [ ] 🧪 **Selenium/Playwright集成**：自动化测试框架深度集成
- [ ] 📋 **配置文件模板**：预设常用配置文件模板（开发/测试/爬虫等）

---

## 📦 打包与部署指南

### 作为Python包安装

```bash
# 从源码安装
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
pip install -e .

# 安装后可直接使用 profilepilot 命令
profilepilot --version
```

### 作为独立脚本运行

```bash
# 下载源码后直接运行
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
python -m profilepilot <command>
```

### 兼容环境

| 环境 | 最低版本 | 说明 |
|------|----------|------|
| Python | 3.8+ | 推荐3.10+ |
| Windows | 10+ | 支持Chrome/Edge/Brave/Firefox |
| macOS | 10.15+ | 支持Chrome/Edge/Brave/Firefox |
| Linux | Ubuntu 20.04+ | 支持Chrome/Chromium/Brave/Firefox |

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！无论是Bug报告、功能建议还是代码提交。

### 提交规范

请遵循 **Angular Commit Convention**：

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具链相关
```

### 提交流程

1. Fork本仓库
2. 创建功能分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交Pull Request

### Issue反馈

请使用GitHub Issues提交Bug报告或功能建议，请包含：
- 操作系统版本
- Python版本
- 浏览器版本
- 复现步骤
- 预期行为与实际行为

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2026 ProfilePilot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<a id="-繁體中文"></a>

## 🎉 專案介紹

**ProfilePilot** 是一款輕量級的瀏覽器設定檔智慧管理與隔離引擎，專為開發者、測試工程師和隱私敏感使用者設計。

### 🔥 解決的核心痛點

- **多帳號隔離困境**：在同一瀏覽器中頻繁切換不同帳號（開發/測試/個人），Cookie和Session互相干擾
- **指紋追蹤風險**：同一瀏覽器指紋被跨站追蹤，隱私洩露嚴重
- **設定檔管理混亂**：手動管理瀏覽器設定檔繁瑣易錯，缺乏統一管理工具
- **批次測試效率低**：需要同時啟動多個隔離的瀏覽器環境進行測試，手動操作效率極低

### ✨ 自研差異化亮點

- **🚫 零外部依賴**：純Python標準函式庫實現，無需安裝任何第三方套件，開箱即用
- **🎯 智慧指紋隨機化**：覆蓋UA、解析度、時區、語言、WebGL、Canvas等12+維度指紋維度
- **🖥️ TUI互動式儀表板**：基於curses的終端圖形介面，即時監控所有設定檔狀態
- **🔍 SQLite完整性檢測**：自動檢測設定檔資料庫損壞，支援一鍵修復
- **⚡ 批次操作引擎**：支援批次建立/刪除/啟動設定檔，大幅提升測試效率

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **多瀏覽器支援** | 支援 **Chrome**、**Edge**、**Firefox**、**Brave** 四大主流瀏覽器，自動偵測系統已安裝瀏覽器 |
| 🛡️ **設定檔隔離** | 每個設定檔擁有獨立的Cookie、快取、擴充功能、書籤，完全隔離互不干擾 |
| 🎭 **指紋隨機化** | 12+維度指紋隨機化：User-Agent、螢幕解析度、時區、語言偏好、WebGL渲染器、Canvas種子、字型列表、硬體並行數、裝置記憶體等 |
| 🏥 **健康檢查** | 自動檢測設定檔大小、SQLite資料庫完整性、過期設定檔，支援一鍵清理 |
| 📊 **統計分析** | 設定檔總數、瀏覽器類型分佈、磁碟佔用排行、使用頻率統計 |
| 🖥️ **TUI儀表板** | 互動式終端圖形介面，快捷鍵操作，即時搜尋過濾 |
| 📦 **批次操作** | 批次建立/刪除/啟動設定檔，支援自訂前綴和數量 |
| 📤 **多格式匯出** | 支援JSON和CSV格式匯出設定檔列表和詳情 |
| 🚀 **一鍵啟動** | 使用瀏覽器原生參數啟動隔離設定檔，支援自訂URL |
| 🔧 **跨平台相容** | 完美支援Windows、macOS、Linux三大平台 |

---

## 🚀 快速開始

### 環境需求

- **Python** 3.8 或更高版本
- **作業系統**：Windows 10+ / macOS 10.15+ / Ubuntu 20.04+ 或其他主流Linux發行版
- **瀏覽器**（可選）：Chrome、Edge、Firefox、Brave（自動偵測已安裝瀏覽器）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot

# 安裝（開發模式）
pip install -e .

# 或者直接執行（無需安裝）
python -m profilepilot --help
```

### 快速上手

```bash
# 1. 初始化設定
profilepilot init

# 2. 建立一個Chrome設定檔
profilepilot create work-chrome --browser chrome

# 3. 建立一個帶隨機指紋的Firefox設定檔
profilepilot create test-firefox --browser firefox --fingerprint

# 4. 列出所有設定檔
profilepilot list

# 5. 啟動設定檔
profilepilot launch work-chrome --url https://github.com

# 6. 開啟TUI互動式儀表板
profilepilot dashboard
```

---

## 📖 詳細使用指南

### 設定檔管理

```bash
# 建立設定檔（支援 --browser chrome|edge|firefox|brave）
profilepilot create my-profile --browser chrome

# 建立帶指紋隨機化的設定檔
profilepilot create stealth-profile --browser chrome --fingerprint

# 刪除設定檔（安全刪除，需確認）
profilepilot delete my-profile

# 強制刪除（跳過確認）
profilepilot delete my-profile --force

# 複製設定檔（完整複製所有資料）
profilepilot clone my-profile my-profile-copy

# 列出所有設定檔（表格/JSON/CSV格式）
profilepilot list --format table
profilepilot list --format json
profilepilot list --browser chrome --sort size
```

### 指紋管理

```bash
# 為設定檔生成隨機指紋
profilepilot fingerprint my-profile

# 查看目前指紋資訊
profilepilot fingerprint my-profile --show
```

### 健康檢查與清理

```bash
# 執行全面健康檢查
profilepilot health

# 檢查指定設定檔
profilepilot health --name my-profile

# 自動修復問題
profilepilot health --fix

# 清理30天未使用的設定檔（預覽模式）
profilepilot cleanup --days 30 --dry-run

# 實際執行清理
profilepilot cleanup --days 30
```

### 批次操作

```bash
# 批次建立5個Chrome設定檔
profilepilot batch create 5 --browser chrome --prefix test

# 批次建立帶指紋的設定檔
profilepilot batch create 10 --browser chrome --prefix account --fingerprint

# 批次刪除符合前綴的設定檔
profilepilot batch delete --prefix test
```

### 統計與匯出

```bash
# 查看統計資訊
profilepilot stats

# 匯出為JSON
profilepilot export --format json --output profiles.json

# 匯出為CSV
profilepilot export --format csv --output profiles.csv
```

### TUI儀表板

```bash
# 啟動互動式儀表板
profilepilot dashboard

# 快捷鍵說明：
# ↑/↓    上下選擇
# Enter   啟動選中設定檔
# d       刪除選中設定檔
# n       建立新設定檔
# r       重新整理列表
# /       搜尋過濾
# q       離開
```

---

## 💡 設計思路與迭代規劃

### 設計理念

ProfilePilot遵循**「輕量、隔離、智慧」**三大設計原則：

1. **輕量化**：零外部依賴，純Python標準函式庫實現，安裝即用，不增加系統負擔
2. **強隔離**：每個設定檔完全獨立，Cookie/快取/擴充功能/指紋全面隔離
3. **智慧化**：自動偵測瀏覽器、自動健康檢查、智慧指紋生成、批次自動化操作

### 技術選型

| 技術 | 選型原因 |
|------|----------|
| Python 3.8+ | 跨平台相容性好，標準函式庫豐富，開發效率高 |
| argparse | 標準函式庫CLI框架，無額外依賴 |
| curses | 標準函式庫TUI框架，原生終端圖形介面 |
| sqlite3 | 標準函式庫資料庫模組，用於健康檢查 |
| subprocess | 標準函式庫程序管理，用於啟動瀏覽器 |

### 後續迭代計畫

- [ ] 🔗 **代理綁定**：為每個設定檔綁定獨立代理（HTTP/SOCKS5）
- [ ] 📸 **自動化截圖**：設定檔啟動後自動截圖存檔
- [ ] 🔄 **設定檔同步**：支援跨裝置設定檔同步
- [ ] 🧪 **Selenium/Playwright整合**：自動化測試框架深度整合
- [ ] 📋 **設定檔範本**：預設常用設定檔範本（開發/測試/爬蟲等）

---

## 📦 打包與部署指南

### 作為Python套件安裝

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
pip install -e .

# 安裝後可直接使用 profilepilot 命令
profilepilot --version
```

### 作為獨立腳本執行

```bash
# 下載原始碼後直接執行
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
python -m profilepilot <command>
```

### 相容環境

| 環境 | 最低版本 | 說明 |
|------|----------|------|
| Python | 3.8+ | 建議3.10+ |
| Windows | 10+ | 支援Chrome/Edge/Brave/Firefox |
| macOS | 10.15+ | 支援Chrome/Edge/Brave/Firefox |
| Linux | Ubuntu 20.04+ | 支援Chrome/Chromium/Brave/Firefox |

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！無論是Bug回報、功能建議還是程式碼提交。

### 提交規範

請遵循 **Angular Commit Convention**：

```
feat: 新增功能
fix: 修復問題
docs: 文件更新
refactor: 程式碼重構
test: 測試相關
chore: 建構/工具鏈相關
```

### 提交流程

1. Fork本倉庫
2. 建立功能分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交Pull Request

### Issue回饋

請使用GitHub Issues提交Bug回報或功能建議，請包含：
- 作業系統版本
- Python版本
- 瀏覽器版本
- 重現步驟
- 預期行為與實際行為

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="-english"></a>

## 🎉 Introduction

**ProfilePilot** is a lightweight browser profile intelligent management and isolation engine CLI, designed for developers, QA engineers, and privacy-conscious users.

### 🔥 Core Problems Solved

- **Multi-Account Isolation**: Constantly switching between different accounts (dev/test/personal) in the same browser causes Cookie and Session conflicts
- **Fingerprint Tracking Risks**: The same browser fingerprint is tracked across sites, leading to serious privacy leaks
- **Chaotic Profile Management**: Manually managing browser profiles is tedious and error-prone without a unified tool
- **Low Batch Testing Efficiency**: Launching multiple isolated browser environments for testing manually is extremely inefficient

### ✨ Unique Differentiators

- **🚫 Zero External Dependencies**: Built entirely with Python standard library, no third-party packages needed
- **🎯 Smart Fingerprint Randomization**: Covers 12+ fingerprint dimensions including UA, resolution, timezone, language, WebGL, Canvas, and more
- **🖥️ TUI Interactive Dashboard**: Curses-based terminal graphical interface for real-time profile monitoring
- **🔍 SQLite Integrity Detection**: Automatically detects corrupted profile databases with one-click repair
- **⚡ Batch Operations Engine**: Supports batch create/delete/launch profiles for maximum testing efficiency

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🌐 **Multi-Browser Support** | Supports **Chrome**, **Edge**, **Firefox**, **Brave** with auto-detection of installed browsers |
| 🛡️ **Profile Isolation** | Each profile has independent cookies, cache, extensions, and bookmarks — fully isolated |
| 🎭 **Fingerprint Randomization** | 12+ dimensions: User-Agent, screen resolution, timezone, language, WebGL renderer, Canvas seed, font list, hardware concurrency, device memory, etc. |
| 🏥 **Health Check** | Auto-detects profile size, SQLite database integrity, expired profiles with one-click cleanup |
| 📊 **Statistics & Analytics** | Profile count, browser distribution, disk usage ranking, usage frequency stats |
| 🖥️ **TUI Dashboard** | Interactive terminal GUI with keyboard shortcuts and real-time search filtering |
| 📦 **Batch Operations** | Batch create/delete/launch profiles with custom prefix and count |
| 📤 **Multi-Format Export** | Export profile lists and details in JSON and CSV formats |
| 🚀 **One-Click Launch** | Launch isolated profiles using native browser parameters with custom URL support |
| 🔧 **Cross-Platform** | Full support for Windows, macOS, and Linux |

---

## 🚀 Quick Start

### Requirements

- **Python** 3.8 or higher
- **OS**: Windows 10+ / macOS 10.15+ / Ubuntu 20.04+ or other mainstream Linux distributions
- **Browser** (optional): Chrome, Edge, Firefox, Brave (auto-detected)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot

# Install (development mode)
pip install -e .

# Or run directly without installation
python -m profilepilot --help
```

### Quick Demo

```bash
# 1. Initialize configuration
profilepilot init

# 2. Create a Chrome profile
profilepilot create work-chrome --browser chrome

# 3. Create a Firefox profile with random fingerprint
profilepilot create test-firefox --browser firefox --fingerprint

# 4. List all profiles
profilepilot list

# 5. Launch a profile
profilepilot launch work-chrome --url https://github.com

# 6. Open TUI interactive dashboard
profilepilot dashboard
```

---

## 📖 Detailed Usage Guide

### Profile Management

```bash
# Create a profile (--browser chrome|edge|firefox|brave)
profilepilot create my-profile --browser chrome

# Create a profile with fingerprint randomization
profilepilot create stealth-profile --browser chrome --fingerprint

# Delete a profile (safe delete with confirmation)
profilepilot delete my-profile

# Force delete (skip confirmation)
profilepilot delete my-profile --force

# Clone a profile (full data copy)
profilepilot clone my-profile my-profile-copy

# List all profiles (table/json/csv format)
profilepilot list --format table
profilepilot list --format json
profilepilot list --browser chrome --sort size
```

### Fingerprint Management

```bash
# Generate random fingerprint for a profile
profilepilot fingerprint my-profile

# Show current fingerprint info
profilepilot fingerprint my-profile --show
```

### Health Check & Cleanup

```bash
# Run full health check
profilepilot health

# Check specific profile
profilepilot health --name my-profile

# Auto-fix issues
profilepilot health --fix

# Preview cleanup of profiles unused for 30 days
profilepilot cleanup --days 30 --dry-run

# Execute cleanup
profilepilot cleanup --days 30
```

### Batch Operations

```bash
# Batch create 5 Chrome profiles
profilepilot batch create 5 --browser chrome --prefix test

# Batch create profiles with fingerprints
profilepilot batch create 10 --browser chrome --prefix account --fingerprint

# Batch delete profiles matching prefix
profilepilot batch delete --prefix test
```

### Statistics & Export

```bash
# View statistics
profilepilot stats

# Export as JSON
profilepilot export --format json --output profiles.json

# Export as CSV
profilepilot export --format csv --output profiles.csv
```

### TUI Dashboard

```bash
# Launch interactive dashboard
profilepilot dashboard

# Keyboard shortcuts:
# ↑/↓    Navigate up/down
# Enter   Launch selected profile
# d       Delete selected profile
# n       Create new profile
# r       Refresh list
# /       Search filter
# q       Quit
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

ProfilePilot follows three core design principles: **"Lightweight, Isolated, Intelligent"**

1. **Lightweight**: Zero external dependencies, pure Python standard library, install and run instantly
2. **Strong Isolation**: Each profile is fully independent with isolated cookies/cache/extensions/fingerprints
3. **Intelligent**: Auto browser detection, auto health checks, smart fingerprint generation, batch automation

### Technology Choices

| Technology | Reason |
|------------|--------|
| Python 3.8+ | Excellent cross-platform compatibility, rich standard library, high development efficiency |
| argparse | Standard library CLI framework, no extra dependencies |
| curses | Standard library TUI framework, native terminal GUI |
| sqlite3 | Standard library database module for health checks |
| subprocess | Standard library process management for browser launching |

### Roadmap

- [ ] 🔗 **Proxy Binding**: Bind independent proxies (HTTP/SOCKS5) to each profile
- [ ] 📸 **Auto Screenshot**: Automatically capture screenshots after profile launch
- [ ] 🔄 **Profile Sync**: Cross-device profile synchronization
- [ ] 🧪 **Selenium/Playwright Integration**: Deep integration with automation testing frameworks
- [ ] 📋 **Profile Templates**: Pre-built templates for common use cases (dev/test/scraping, etc.)

---

## 📦 Packaging & Deployment

### Install as Python Package

```bash
# Install from source
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
pip install -e .

# Use profilepilot command after installation
profilepilot --version
```

### Run as Standalone Script

```bash
# Download and run directly
git clone https://github.com/gitstq/ProfilePilot.git
cd ProfilePilot
python -m profilepilot <command>
```

### Compatible Environments

| Environment | Minimum Version | Notes |
|-------------|----------------|-------|
| Python | 3.8+ | 3.10+ recommended |
| Windows | 10+ | Chrome/Edge/Brave/Firefox |
| macOS | 10.15+ | Chrome/Edge/Brave/Firefox |
| Linux | Ubuntu 20.04+ | Chrome/Chromium/Brave/Firefox |

---

## 🤝 Contributing

We welcome all forms of contributions! Whether it's bug reports, feature suggestions, or code submissions.

### Commit Convention

Please follow the **Angular Commit Convention**:

```
feat: new feature
fix: bug fix
docs: documentation update
refactor: code refactoring
test: test related
chore: build/toolchain related
```

### Contribution Workflow

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push the branch: `git push origin feature/amazing-feature`
5. Submit a Pull Request

### Issue Reporting

Please use GitHub Issues to submit bug reports or feature requests. Include:
- OS version
- Python version
- Browser version
- Steps to reproduce
- Expected vs actual behavior

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2026 ProfilePilot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
