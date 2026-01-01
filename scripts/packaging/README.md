# 打包与发布

本目录包含 SciVis Pro 的打包和发布相关脚本。

## 目录结构

```
packaging/
├── pyinstaller_config.py      # PyInstaller 配置
├── pyinstaller.spec           # PyInstaller 规格文件
├── windows/                   # Windows 打包
│   ├── build_windows.py
│   └── installer.iss
├── macos/                     # macOS 打包
│   ├── build_macos.py
│   └── Info.plist
├── linux/                     # Linux 打包
│   ├── build_linux.py
│   └── scivis-pro.desktop
├── version/                   # 版本管理
│   └── version.py
└── release/                   # 发布脚本
    ├── prepare_release.py
    └── upload_release.py
```

## 快速开始

### Windows

```bash
python scripts/packaging/windows/build_windows.py
```

需要：
- Python 3.10+
- PyInstaller
- Inno Setup（可选，用于创建安装程序）

### macOS

```bash
python scripts/packaging/macos/build_macos.py
```

需要：
- Python 3.10+
- PyInstaller
- 代码签名证书（可选）
- Apple Developer 账号（用于公证，可选）

环境变量：
- `CODESIGN_IDENTITY`: 代码签名证书
- `APPLE_ID`: Apple ID
- `APPLE_APP_SPECIFIC_PASSWORD`: App 专用密码
- `APPLE_TEAM_ID`: Team ID

### Linux

```bash
python scripts/packaging/linux/build_linux.py
```

需要：
- Python 3.10+
- PyInstaller
- AppImage Tool（用于创建 AppImage）
- dpkg-deb（用于创建 .deb 包）
- rpmbuild（用于创建 .rpm 包）

## 版本管理

### 查看当前版本

```bash
python scripts/packaging/version/version.py get
```

### 设置版本

```bash
python scripts/packaging/version/version.py set 1.0.0
```

### 增加版本

```bash
python scripts/packaging/version/version.py increment patch  # 1.0.0 -> 1.0.1
python scripts/packaging/version/version.py increment minor  # 1.0.0 -> 1.1.0
python scripts/packaging/version/version.py increment major  # 1.0.0 -> 2.0.0
```

## 发布流程

### 1. 准备发布

```bash
python scripts/packaging/release/prepare_release.py --version 1.0.0
```

这会：
- 更新版本号
- 生成 CHANGELOG.md
- 生成 RELEASE_NOTES.md

### 2. 构建

构建所有平台的发布包（通过 CI/CD 或手动）。

### 3. 创建 GitHub Release

通过 GitHub Actions 自动创建，或手动创建。

### 4. 上传发布包

```bash
python scripts/packaging/release/upload_release.py \
    --version 1.0.0 \
    --github-token <token> \
    --platform all
```

## CI/CD

GitHub Actions 工作流：

- **build.yml**: 构建和测试
- **release.yml**: 发布流程

### 触发构建

推送到 main/develop 分支或创建 Pull Request。

### 触发发布

创建标签（`v*`）或手动触发工作流。

## 配置

### PyInstaller 配置

编辑 `pyinstaller_config.py` 以：
- 添加隐藏导入
- 包含数据文件
- 排除模块（减小体积）
- 配置图标

### 平台特定配置

- **Windows**: 编辑 `windows/installer.iss`
- **macOS**: 编辑 `macos/Info.plist`
- **Linux**: 编辑 `linux/scivis-pro.desktop`

## 故障排除

### 文件大小过大

- 在 `pyinstaller_config.py` 中添加更多排除模块
- 使用 UPX 压缩（如果可用）
- 检查是否包含不必要的资源文件

### 运行时错误

- 检查隐藏导入列表
- 确保所有数据文件已包含
- 查看 PyInstaller 生成的警告

### 代码签名问题（macOS）

- 确保证书正确安装
- 检查证书是否过期
- 验证签名：`codesign --verify --deep --strict <app>`

## 相关文档

- [PyInstaller 文档](https://pyinstaller.org/)
- [Inno Setup 文档](https://jrsoftware.org/ishelp/)
- [macOS 代码签名](https://developer.apple.com/documentation/security/code_signing_services)
- [GitHub Actions](https://docs.github.com/en/actions)

