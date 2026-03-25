# Contributing

## 目标

这个项目正在从单页 demo 演进成一个可持续扩展的 AI 旅行系统。

贡献时请优先服务 3 个原则：

1. 不要为了“看起来先进”而先做大重构
2. 优先让用户闭环更完整
3. 优先让别人更容易继续接着改

## 当前协作主线

- 产品路线：`docs/ai-native-roadmap.md`
- Phase 1 交付边界：`docs/phase-1-delivery-plan.md`
- 集成验收标准：`docs/integration-checklist.md`

## 建议贡献方向

### 前端

- 结构化旅行画像展示
- 结构化推荐卡片
- 行程生成表单与结果页
- 地图交互和状态同步

### 后端

- AI provider 抽象
- 输出 schema 稳定化
- 历史记录查询扩展
- 数据模型演进

### 开源交付

- README 优化
- 文档补齐
- smoke test / 回归测试
- issue 模板和任务拆分

## 本地开发

### 启动项目

```bash
cd /Users/wangkairui/SmartJourneyMap
./run_local.sh
```

### 跑 smoke test

```bash
cd /Users/wangkairui/SmartJourneyMap
./.venv/bin/python scripts/smoke_test.py
```

## 提交建议

提交前请至少确认：

1. 改动范围是否清楚
2. 有没有破坏现有 API
3. 文档是否需要同步更新
4. 是否可以通过 smoke test 或等价验证

## 工程约束

- 现阶段优先保持 Python 3.9 兼容
- 新增 AI 接口尽量返回结构化 JSON
- 持久化相关改动优先复用 `backend/storage.py`
- 不要把敏感密钥写入仓库
- 能复用现有文档时，不要重复造一份概念相同的说明
