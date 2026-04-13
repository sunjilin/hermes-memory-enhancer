# 🎬 Hermes Memory Enhancer 演示

## 🚀 快速开始演示

### 1. 安装演示

```bash
# 1. 将技能复制到 Hermes skills 目录
cp -r memory-enhancer/ ~/AppData/Local/hermes/hermes-agent/skills/

# 2. 安装依赖
cd ~/AppData/Local/hermes/hermes-agent/skills/memory-enhancer
pip install -r requirements.txt

# 3. 配置 Hermes (在 config.yaml 中添加)
skills:
  external_dirs:
    - "~/AppData/Local/hermes/hermes-agent/skills/memory-enhancer"
```

### 2. 基本使用演示

#### 对话示例

**用户**: "我正在开发一个 Python 项目，需要实现一个记忆系统。关键功能包括语义搜索、上下文注入和隐私保护。项目使用 SQLite 作为存储后端。"

**Hermes**: "这听起来是个很棒的项目！我注意到你在开发记忆系统。我刚好有一个记忆增强技能可以帮助你。"

*此时，Memory Enhancer 自动存储了用户的消息，并标记了关键词：Python、记忆系统、语义搜索、上下文注入、隐私保护、SQLite*

#### 搜索演示

**用户**: "mem-search 语义搜索"

**Memory Enhancer 响应**:
```
Found 1 memories:
1. [User] 我正在开发一个 Python 项目，需要实现一个记忆系统。关键功能包括语义搜索、上下文注入和隐私保护... (2026-04-13 14:30)
```

#### 隐私保护演示

**用户**: "这个 API 密钥很重要需要保密 <private>sk-abc123def456</private>"

*Memory Enhancer 自动将 API 密钥标记为私有，不会在搜索结果中显示*

### 3. Web UI 演示

访问 `http://localhost:37778` 可以看到：

#### 仪表板界面
```
📊 Memory Statistics:
Total Memories: 1,247
Private Memories: 23
Database Size: 850.3 KB

🔍 Quick Search: [搜索框]
```

#### 搜索结果界面
```
搜索结果: "语义搜索" (找到 15 个结果)

📝 [User] 我正在开发一个 Python 项目...
   🏷️ Tags: python, 记忆系统, 语义搜索
   ⏰ 2小时前  📊 重要性: 0.85

🤖 [Assistant] 这听起来是个很棒的项目！...
   🏷️ Tags: 项目讨论, 记忆系统
   ⏰ 2小时前  📊 重要性: 0.72
```

## 🎯 实际应用场景

### 场景 1: 长期项目开发

**背景**: 一个为期 3 个月的项目开发

**第1天**:
```
用户: "开始新的电商平台项目，技术栈：Python + FastAPI + PostgreSQL
      主要功能：用户管理、商品目录、购物车、支付集成"
```

**第30天**:
```
用户: "mem-search 用户管理"

结果: 找到了第1天的项目规划，包括完整的技术栈和需求
```

**第90天**:
```
用户: "mem-search 支付集成"

结果: 找到了所有关于支付集成的讨论，包括之前解决的 Stripe API 问题
```

### 场景 2: 技术问题解决

**第1次遇到错误**:
```
用户: "FastAPI 返回 500 错误，日志显示数据库连接超时
      怀疑是 PostgreSQL 连接池配置问题"

Assistant: "建议检查数据库连接池设置，增加连接超时时间"
```

**第2次遇到类似问题**:
```
用户: "又遇到数据库连接问题了"

Memory Enhancer 自动注入上下文:
"[相关历史] 之前遇到过类似问题，解决方案是检查连接池配置和超时设置"
```

### 场景 3: 团队协作

**开发者A**:
```
用户A: "完成了用户认证模块，使用 JWT token，有效期24小时
      密钥存储在环境变量中 <private>JWT_SECRET=abc123</private>"
```

**开发者B** (新加入):
```
用户B: "mem-search 用户认证"

结果: 看到了完整的认证方案，但敏感信息已被隐藏
```

## 🔧 高级功能演示

### 1. 记忆压缩

**大量对话后**:
```
用户: "mem-stats"

Memory Enhancer:
📊 Memory Statistics:
Total Memories: 2,156
Private Memories: 45
Database Size: 1.2 MB

💡 建议: 检测到大量旧记忆，建议运行 mem-cleanup
```

**用户**: "mem-cleanup"

**结果**: 自动压缩了 30 天前的 500 条记忆，节省 60% 存储空间

### 2. 智能上下文注入

**当前问题**:
```
用户: "如何实现商品搜索功能？"

Memory Enhancer 自动注入:
"[历史上下文] 之前讨论过：
- 项目使用 PostgreSQL
- 考虑过全文搜索 vs Elasticsearch
- 决定先用 PostgreSQL 的全文搜索功能
- 搜索字段：商品名称、描述、分类"
```

### 3. 语义搜索演示

**模糊搜索**:
```
用户: "mem-search 那个关于数据库的东西"

结果: 找到了关于数据库设计的讨论，尽管没有完全匹配的关键词

相关性排序:
1. 数据库设计讨论 (相似度: 95%)
2. 数据库优化建议 (相似度: 87%)
3. 数据库迁移方案 (相似度: 72%)
```

## 📈 性能演示

### 搜索速度测试
```
测试数据: 10,000 条记忆记录
搜索查询: "Python 项目架构"

结果:
- 搜索时间: 45ms
- 返回结果: 23 条相关记忆
- 内存使用: 12MB
```

### 存储效率
```
原始对话数据: 2.5MB
压缩后存储: 1.1MB
压缩率: 56%

清理策略:
- 保留最近 30 天的详细记录
- 30-90 天: 压缩摘要
- 90 天以上: 可选择删除
```

## 🎨 Web UI 功能展示

### 1. 实时仪表板
- 📊 记忆统计图表
- 📈 使用趋势分析
- 🔍 快速搜索框
- 🏷️ 标签云显示

### 2. 高级搜索界面
- 📝 全文搜索
- 🏷️ 标签过滤
- 📅 时间范围选择
- 📊 重要性筛选
- 🔒 隐私内容切换

### 3. 记忆详情页面
- 📄 完整记忆内容
- 🏷️ 自动提取标签
- 🔗 相关记忆链接
- 📊 重要性评分
- 🕒 时间线视图

## 🔒 隐私保护演示

### 隐私标签使用
```
用户: "公司内部文档地址 <private>https://internal.company.com/docs</private>
      公开文档地址 https://docs.company.com"

搜索结果:
- ✅ 显示: "公开文档地址 https://docs.company.com"
- ❌ 隐藏: "公司内部文档地址 [私有内容已隐藏]"
```

### 隐私统计
```
用户: "mem-stats"

📊 隐私统计:
- 总记忆: 1,247
- 私有记忆: 23 (1.8%)
- 敏感标签: 15
- 自动检测的敏感内容: 8
```

---

**演示总结**:

Hermes Memory Enhancer 不仅仅是一个记忆工具，它是你的 AI 助手的大脑扩展。通过这个演示，你可以看到它如何：

1. 🚀 **提升效率**: 快速找到历史信息，避免重复解释
2. 🧠 **增强智能**: 提供相关上下文，帮助 AI 更好理解
3. 🔒 **保护隐私**: 智能识别和保护敏感信息
4. 📊 **可视化**: 提供直观的管理界面
5. ⚡ **自动化**: 智能压缩和清理，无需手动管理

准备好体验 AI 助手的记忆革命了吗？ 🎉