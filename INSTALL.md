# 安装说明

## 1. 克隆项目

```bash
git clone https://github.com/fbbDirge/group-friend.git create-qunyou
cd create-qunyou
```

## 2. 安装依赖

```bash
pip install -r requirements.txt
```

当前仅依赖：

- `pypinyin`：将中文群友名稳定转成 slug

## 3. 本地脚本用法

### 创建一个群友 Skill

```bash
python tools/skill_writer.py \
  --action create \
  --name "阿辉" \
  --meta ./tmp/meta.json \
  --topic ./tmp/topic.md \
  --interaction ./tmp/interaction.md \
  --persona ./tmp/persona.md
```

### 列出已有群友

```bash
python tools/skill_writer.py --action list
```

### 用 archetype 直接生成

```bash
python tools/skill_writer.py --action create-archetype --archetype tech-buddy
```

### 回滚版本

```bash
python tools/version_manager.py --action rollback --slug a-hui --version v1
```
