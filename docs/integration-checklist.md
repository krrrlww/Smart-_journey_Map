# Integration Checklist

## 目标

这份文档用于说明当前 Phase 1 的最小集成验收范围，确保项目不是“各模块各自能跑”，而是已经具备基础联调能力。

## 当前验收范围

### 基础服务

- `GET /health` 返回 `200`
- `GET /api/config` 返回 `200`

### 持久化

- `PUT /api/visited-cities` 可写入访问城市
- `GET /api/visited-cities` 可读回访问城市

### 结构化 AI 能力

- `POST /api/profile/refresh` 能返回结构化旅行画像
- `POST /api/recommendations/generate` 能返回结构化推荐结果
- `POST /api/itineraries/generate` 能返回结构化行程结果

### 历史查询

- `GET /api/profile/latest` 能读到最新画像
- `GET /api/recommendations/history` 能读到推荐历史
- `GET /api/itineraries/history` 能读到行程历史

## 推荐验收方式

### 方式 1：直接跑 smoke test

```bash
cd /Users/wangkairui/SmartJourneyMap
./.venv/bin/python scripts/smoke_test.py
```

### 方式 2：手动接口检查

先启动项目：

```bash
cd /Users/wangkairui/SmartJourneyMap
./run_local.sh
```

再手动检查：

```bash
curl http://127.0.0.1:18080/health
curl http://127.0.0.1:18080/api/config
```

## 验收通过标准

满足以下条件即可认为当前 Phase 1 基础联调通过：

1. 基础服务可启动
2. 持久化接口可读写
3. 结构化 AI 接口的返回格式稳定
4. 结构化 AI 输出能落入历史存储
5. README、路线图、Phase 1 文档之间的入口关系清晰

## 下一步验收方向

当前文档只覆盖后端与最小链路。

后续应继续补：

- 前端结构化结果展示验收
- 地图状态与服务端持久化同步验收
- 真模型响应下的质量验收
- README 首屏 demo 体验验收
