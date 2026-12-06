# ADR-101: data-platform 采用 Litestar + Granian(对齐仓内统一栈)
状态: Accepted | 日期: 2026-12-06 | 决策人: 用户(P0 确认)

## 背景
data-platform(阶段16)初版用 FastAPI+uvicorn; 同仓 agent-service/kt-service 均为 Litestar 2.15+Granian。仓内技术栈异构, 违反"公共能力共享包优先"的技术一致性侧面。

## 决策
data-platform 迁移至 **Litestar + Granian**(与 agent/kt 对齐)。理由:
1. Litestar v2.25(v3 开发中): 全异步、DTO 校验、内建限流/压缩/CORS、生命周期钩子(after_startup 用于表目录向量预计算);
2. Granian(Rust+Hyper+Tokio): HTTP/2、backpressure 并发限流、Prometheus 指标导出、吞吐优先;
3. 仓内一致性价值 > 单框架熟悉度; 迁移成本 5 端点。

## 后果
- 正: 栈统一、指标导出开箱、异步全链。
- 负: 团队需维护 Litestar 语法(与 agent/kt 共享经验, 可接受)。
- Supersedes: 无 | 关联: 阶段16 初版实现
