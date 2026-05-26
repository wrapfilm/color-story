# 门店营销素材生成助手

一个基于 Python + Streamlit 的门店营销素材生成助手原型，用于按照标准 SOP 逐步完成需求采集、提示词生成、图片生成、文案生成、后期优化与结果导出。

## 当前阶段

当前已完成以下基础模块：

- 项目目录结构
- 本地配置存储
- 数据模型定义
- Provider 基类与注册表
- 设置页
- 需求输入页
- 提示词生成页
- 文案生成页
- 图片生成页
- OpenAI-compatible 第二阶段调用
- Streamlit 主入口

后续可继续扩展：

- 后期排版预览
- 结果导出

## 项目结构

```text
color-change-tool/
├─ app.py
├─ requirements.txt
├─ README.md
├─ data/
│  └─ app_config.json
└─ src/
   ├─ __init__.py
   ├─ core/
   │  ├─ __init__.py
   │  ├─ config_store.py
   │  └─ session_state.py
   ├─ models/
   │  ├─ __init__.py
   │  └─ schemas.py
   ├─ pages/
   │  ├─ __init__.py
   │  ├─ copywriting_page.py
   │  ├─ image_page.py
   │  ├─ prompt_page.py
   │  ├─ requirement_page.py
   │  └─ settings_page.py
   └─ providers/
      ├─ __init__.py
      ├─ base.py
      ├─ openai_compatible.py
      └─ registry.py
```

## 安装

```bash
pip install -r requirements.txt
```

## 启动

```bash
streamlit run app.py
```

## 配置说明

应用不会内置任何 API Key。请在“设置”页中自行填写：

- provider
- test_mode
- api_key
- base_url
- text_model
- image_model
- temperature
- max_tokens
- image_size
- image_count

配置默认保存在本地 `data/app_config.json`，并同步写入当前会话状态。

## Provider 规划

当前已预留以下 provider 结构：

- 通义
- 智谱
- DeepSeek
- Kimi
- MiniMax
- SiliconFlow
- OpenAI-compatible

Provider 统一接口：

- `generate_prompt()`
- `generate_copywriting()`
- `generate_image()`

如果某个 provider 暂不支持图片生成，后续实现时可通过能力声明自动退化为“仅生成提示词”。

## 第二阶段测试

当前可直接测试以下流程：

1. 在设置页填写 OpenAI-compatible 接口参数
2. 在需求输入页保存业务需求
3. 在提示词生成页生成并编辑提示词
4. 在文案生成页生成标题、副标题、卖点、CTA、朋友圈文案、社群文案
5. 在图片生成页基于提示词请求出图

说明：

- 若当前服务商不支持 `images.generate`，图片页会给出明确错误提示，此时仍可继续测试提示词和文案能力
- 目前其余 provider 仍为预留结构，真实调用优先通过 OpenAI-compatible 入口验证
- 若只想测试页面流程，可在设置页开启“测试模式（无需 API Key）”，系统会返回模拟的提示词、文案和占位图片链接


