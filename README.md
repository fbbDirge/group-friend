# 群友.skill

> 把群聊记录、梗图语气、常见话题和互怼方式，蒸馏成可复用的 `Skill`。


它适合做三类事：

- 从真实群聊里提炼某位群友的说话方式、知识偏好和互动边界
- 生成一个预置 archetype 群友，例如技术群友、情报群友、梗王群友
- 把“这个人平时怎么回你、会关注什么、怎么问他更有效”固化成可调用 Skill

---

## 支持的数据来源

| 来源 | 聊天记录 | 梗/语气 | 链接/情报 | 备注 |
|------|:-------:|:------:|:--------:|------|
| 微信 / QQ / Telegram 导出 | ✅ | ✅ | ✅ | txt / html / csv / 纯文本 |
| 飞书 / Discord / Slack | ✅ | ✅ | ✅ | 复制文本或导出 |
| Markdown / 文本复盘 | ✅ | ✅ | ✅ | 群公告、周报、总结 |
| 链接合集 / 收藏夹 | — | — | ✅ | 可还原“情报型群友”风格 |
| 直接粘贴聊天片段 | ✅ | ✅ | ✅ | 最轻量输入方式 |

---

## 安装

### Claude Code

```bash
mkdir -p .claude/skills
git clone https://github.com/fbbDirge/group-friend.git .claude/skills/create-qunyou
```

### 依赖

```bash
pip install -r requirements.txt
```

---

## 使用

在支持 Skill 的客户端里调用：

```text
/create-qunyou
```

按提示输入群友称呼、所在群/身份、兴趣标签、聊天材料。

完成后可用：

| 命令 | 说明 |
|------|------|
| `/list-qunyou` | 列出所有已生成的群友 Skill |
| `/{slug}` | 调用完整 Skill |
| `/{slug}-topic` | 仅看他对话题/问题的判断方式 |
| `/{slug}-interaction` | 仅看如何跟他沟通、求助、接梗 |
| `/{slug}-persona` | 仅看他的语气、人设、群聊存在感 |
| `/qunyou-rollback {slug} {version}` | 回滚历史版本 |
| `/delete-qunyou {slug}` | 删除 |

---

## 预置 archetypes

当前内置：

- `tech-buddy`
- `intel-buddy`
- `meme-buddy`

示例：

```text
给我一个技术群友
给我一个情报群友，帮我整理今天 AI 圈更新
给我一个梗王群友，陪我润色群公告
```

---

## 生成的 Skill 结构

每个群友 Skill 由三部分组成：

| 部分 | 内容 |
|------|------|
| **Part A — Topic Lens** | 他通常会关注什么、如何判断一条消息/问题/链接值不值得回 |
| **Part B — Interaction Guide** | 怎样问他更容易拿到有效回复，怎样接梗不会踩雷 |
| **Part C — Persona** | 语气、节奏、常用表达、情绪风格、群内角色 |

运行逻辑：

`收到问题 -> Persona 定语气 -> Topic Lens 判断内容 -> Interaction Guide 给沟通动作 -> 按群友风格输出`

---

## 目录结构

```text
群友skills/
├─ SKILL.md
├─ README.md
├─ INSTALL.md
├─ requirements.txt
├─ prompts/
├─ tools/
├─ archetypes/
└─ members/
```

---

## 注意事项

- 真实聊天材料越多，Skill 越像“这个人本人在群里会怎么回”
- 如果只有语气没有上下文，生成结果会更像“人设”，不一定像“判断逻辑”
- archetype 适合做风格模拟，不等于精确复刻现实中的某个人
