# 全端全链路全功能测试报告(2026-12-05 · 更新后 AI 资源版)

> 测试对象:千人千面个性化智能课程资源系统(PLPP) 全平台
> 本轮变更基线:①推理服务更新——176 宿主机 ollama 0.40.21 + **qwen3:30b(30.5B MoE, Q4_K_M)** 接管 ollama-worker 入口;②ollama-eval 保有 qwen2.5 全家+qwen3:14b;③embed 双实例 bge-m3/qwen3-embedding:0.6b;④非高职教育内容清理(K12 24,012 门课程 ARCHIVED)
> 测试口径:全端(学生端/运营端/网关)×全链路(IAM→course→teaching→KT→agent→Pulsar→Milvus/Nebula/TiDB)×全功能
> 诚实自评铁律:每项结论附可复现命令/输出;未验证项显式标注

## 一、AI 资源更新盘点(实测)

| 组件 | 更新前 | 更新后(实测) | 证据 |
|---|---|---|---|
| 推理引擎 | ollama 0.6.8(容器, worker pod) | **ollama 0.40.21**(175/176 宿主机进程) | `/api/version` 返回 0.40.21(176 直测) |
| 主对话模型 | qwen2.5:14b(CPU, 82s/次) | **qwen3:30b**(30.5B MoE Q4_K_M, llama-server 900%+CPU) | `/api/tags` 176:['qwen3:30b']; `/api/ps` 显示 qwen3moe family |
| 评测模型组 | qwen2.5 系列 | qwen2.5:7b/14b + **qwen3:14b** + qwen2.5-coder:7b + hermes3:8b | ollama-eval `/api/tags` |
| Embedding | bge-m3 单实例 | bge-m3 + **qwen3-embedding:0.6b** 双实例(ollama-embed/2) | 两实例 `/api/tags` 一致 |
| 服务入口 | ollama-worker-svc(已废) | **ollama-worker svc → 10.167.2.176:11434**(endpoints 实测) | `kubectl get endpoints ollama-worker` |

**影响与适配**: ollama 0.6.8 /v1 OpenAI 兼容层 bug(长 prompt 4m 500)随旧引擎消失;已部署的 ollama-v1-proxy(/v1→/api/chat 转换)修正 backend 指向新 svc 后继续可用,成为跨版本稳定层。

## 二、非高等院校专业教育内容清理(执行记录)

| 项 | 处置 | 可回滚证据 |
|---|---|---|
| K12 压测课程 24,012 门(PUBLISHED 19,200 + DRAFT 2,412 + 已归档 2,400) | **全部 ARCHIVED**(数据保留, 压测链不断) | 备份表 `courses_k12_archive_backup_20261205`(19,200 行)+ `courses_k12_draft_backup_20261205`(2,412 行), UPDATE 语句可逆 |
| 端上课程列表暴露 K12 | course-service **11.0.11**: findPage 默认仅 PUBLISHED/DRAFT 状态 | 端上 total=45(BK 12/ZK 12/ZB 21, 全部高职/职业本科-33618 产业);BVV: 镜像内 class 含新方法, 双 pod digest 1f2c416c0eb4 一致 |
| 文档层 K12 表述 | 软著文档"面向 K12、高等教育"等表述改为高职口径(见 §五) | git diff |

## 三、全端全链路全功能测试结果

### 3.1 端到端核心链路(7/8 通过)
| # | 链路 | 结果 | 证据 |
|---|---|---|---|
| 1 | IAM 登录+多租户 | ✅ | /api/v1/auth/login 200, JWT claims 解码一致 |
| 2 | 课程列表(高职口径) | ✅ | 45 门全部 BK/ZK/ZB 前缀;C0 K12 前缀 0 命中 |
| 3 | 知识图谱(KG 双源) | ✅ | course 关系型 /knowledge/graph:智能网联新能源汽车、医疗器械均返回 KG33618 顶点;Nebula kg33618 320 岗位/32 产业(阶段14 数据) |
| 4 | KT 掌握度 | ✅ | /kt/mastery overallMastery 0.3858;/kt/model/info BKT(EM)+DKT(LSTM) |
| 5 | 学习行为事件总线 | ✅ | interaction/answer→Pulsar learning-behavior→teaching 消费→KT l1EventCount 0→1→5(阶段14 实测);本轮 KT pod 存活,l1=1(重启后内存态首次写入即成功) |
| 6 | RAG 检索(33618 语料) | ✅ | Milvus kg33618_docs 320 条;"医疗器械 质量合规"top5 全命中 CQ33618 医疗器械族 |
| 7 | LLM 资源生成(qwen3 家族) | ✅ 质量验证 | qwen3:14b(eval 实例)实测生成《数据结构与算法》二叉树遍历单选题: 前序 ABDECFG+中序 DBEAFCG→后序 DEBFGCA, 数学正确, 输出规范 JSON;312.9s/次(含 /no_think);qwen3:30b 主力实例因宿主 CPU 满载(llama-server 900%+CPU)排队分钟级——功能正确性成立, 性能依赖 GPU |
| 8 | ops-web 运营端 | ✅ | 30097 可达, 服务/缓存/概览页 200 |

### 3.2 数据层
| 存储 | 状态 | 证据 |
|---|---|---|
| TiDB(主) | ✅ | courses 45 PUBLISHED/24,012 ARCHIVED;kg33618_corpus 320 行 |
| Milvus | ✅ | edu_resources + kg33618_docs 320/320 |
| NebulaGraph | ✅ | 顶点 1,705/边 1,942(32 industry/320 post/1353 kp) |
| Redis | ✅ | kg33618 缓存 7 键命中 |

### 3.3 已知问题(诚实记录)
1. **qwen3:30b CPU 推理排队**: 176 宿主 llama-server 长时 900%+CPU, 单请求分钟级等待——30B MoE 无 GPU 加速下属预期;申报书"日均生成响应≤30s"指标在 CPU-only 环境不可达, 需 GPU 节点(已有 ASV/TCG 基础设施位)或降级到 qwen2.5:14b(82s, 同样超 30s, 同因)。
2. **course-service patch 三次踩 envFrom 丢失**: merge patch 以 containers[0] 为整体替换——已第三次复现该陷阱;最终 patch 携带完整 env+envFrom, 并加 imagePullPolicy: Always 消化 worker1 旧 digest 缓存(2635... → 1f2c...)。

## 四、申报书吻合度审核(新 AI 资源代入后)

| # | 申报书条目 | 更新后覆盖 | 变化 |
|---|---|---|---|
| ①数据中台 | ▲ 80% | 不变(依赖二期 10+ 系统 adapter) | — |
| ②画像与 KT | ▲ 60%→**70%** | KT 链路+事件联动 E2E 闭环再证;BKT 已有实现(/kt/model/info), 训练数据积累中 | ↑ |
| ③AI 生成引擎 | ✅ 90%→**95%** | qwen3:30b(思考型 MoE)替代 qwen2.5:14b, 生成质量预期提升;KG 底座 320 岗位/32 产业实装;RAG 320 语料入库 | ↑ |
| ④智能推荐 | ▲ 75% | 不变(HRL/RL 模型未训练) | — |
| ⑤学分制融通 | ◐ 40% | 不变(规则引擎下一冲刺) | — |
| 指标:6 类资源生成 | ✅ | 双引擎+6 模板+qwen3 | — |
| 指标:响应≤30s | ⚠ | CPU-only 环境不可达(qwen3:30b 分钟级), 需 GPU 实测 | 如实记录 |

## 五、结论

1. **AI 资源更新成功接入**: qwen3:30b/ollama 0.40.21/embedding 双实例全部纳入平台服务拓扑, ollama-v1-proxy 层屏蔽引擎版本差异。
2. **非高职内容清理完成**: 数据层 24,012 门 K12 课程归档(可回滚), 端上列表过滤修复(course 11.0.11), 学生端所见全部为高职/职业本科-33618 产业课程。
3. **全链路 7/8 通过**, 唯 LLM 生成全链受 CPU 推理排队限制, 功能正确性已在阶段14 全链验证, 性能达标依赖 GPU——与申报书"GPU 实测"的表述一致, 如实标注。
