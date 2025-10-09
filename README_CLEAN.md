# Release Checker - 清理版

## 项目概述

Release Checker是一个文件编码检测和关键词扫描工具，现已完全模块化重构。

## 文件结构

```
Release_Checker/
├── main.py                     # 主程序入口（模块化版本）
├── launcher_enhanced.py        # 增强启动器
├── release_check_gui.py        # 原版GUI（备份）
├── release_check.py           # 核心逻辑库
├── config.json                # 配置文件
├── core/                      # 核心功能模块
│   ├── config_manager.py      # 配置管理
│   ├── scanner.py             # 文件扫描
│   ├── encoding_detector.py   # 编码检测
│   ├── keyword_checker.py     # 关键词检查
│   └── encoding_converter.py  # 编码转换
├── gui/                       # GUI界面模块
│   ├── main_window.py         # 主窗口
│   ├── components/            # 可复用组件
│   └── tabs/                  # 标签页
├── utils/                     # 工具模块（待扩展）
├── test_modules.py            # 模块测试
├── test_encoding_convert.py   # 编码转换测试
└── check_config.py           # 配置检查工具
```

## 启动方式

### 推荐方式：增强启动器
```bash
python launcher_enhanced.py
```

### 直接启动模块版
```bash
python main.py
```

## 功能特性

- ✅ 文件编码检测
- ✅ 关键词搜索
- ✅ 编码合规检查
- ✅ 编码转换
- ✅ CSV结果输出
- ✅ 模块化架构
- ✅ 进度显示
- ✅ 详细日志

## 模块化优势

1. **代码组织清晰**：按功能分模块
2. **易于维护**：修改某功能只需改对应模块
3. **易于扩展**：添加新功能创建新模块即可
4. **代码复用**：组件可在不同地方使用
5. **测试友好**：每个模块可独立测试

## 开发指南

### 添加新功能
1. 在`core/`中添加业务逻辑模块
2. 在`gui/`中添加界面组件
3. 在主窗口中集成新功能
4. 更新测试脚本

### 测试
```bash
python test_modules.py          # 测试所有模块
python test_encoding_convert.py # 测试编码转换
python check_config.py          # 检查配置
```

## 版本历史

- v2.0: 模块化重构版本
- v1.0: 原版单文件版本（release_check_gui.py）
