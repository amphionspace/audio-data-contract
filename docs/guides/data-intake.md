# 数据入库

要把训练或评测数据放到 AIDC（研发开发机和训练任务共用的数据盘 `/workspace/data`），按本流程提交。成员只负责上传和填写请求；整理、登记、检查由 AI 在开发机上完成，提交合并请求后由数据负责人审核合并。合并后还要同步数据盘注册表。训练配方引用前，在 Flow「算法流水线」的训练数据目录里核对数据集和版本。

## 成员：上传并提交请求

### 1. 上传到待入库目录

已经在 `/workspace` 下的数据跳过这一步，请求里写目录即可。其他数据用 `ab` 传到：

```text
amphion-audio-backup-1373259071:audio-data-contract/incoming/<姓名全拼>/<YYYYMMDD>-<短名>/
```

```bash
ab push ./antispoof-train amphion-audio-backup-1373259071:audio-data-contract/incoming/zhangsan/20261209-antispoof-train/ --dry-run
ab push ./antispoof-train amphion-audio-backup-1373259071:audio-data-contract/incoming/zhangsan/20261209-antispoof-train/
```

- 短名用小写字母、数字和连字符。一个目录放一批数据，原样上传音频和标注，不必先整理格式。
- 传完再提交请求；提交后不再改动这个目录。要补传或更正，换一个新目录重新提交。
- 只写自己的 `incoming/<姓名全拼>/`。`ab` 自带团队共用凭证，能写整个桶；正式备份区 `audio-data-contract/datasets/` 等只由入库流程和镜像程序写入，这一条靠约定，没有权限隔离。
- 不上传密钥、账号，以及与数据无关的个人信息。

### 2. 在 Flow 提交入库请求

在 Flow Projects 的「模型算法」项目新建任务，标题 `数据入库：<短名>`，正文按模板填写：

```markdown
- 数据位置：（待入库目录，或 /workspace 下的目录）
- 用途：训练 / 评测 / 两者
- 语言：
- 任务类型：（语音识别、伪造语音检测、语音合成……）
- 内容：（一句话说明是什么数据，大约多少条、多少小时）
- 来源：（公开数据集名称和链接 / 自己录制 / 客户提供 / 用什么模型合成）
- 授权与限制：（能否用于训练、能否随模型交付给客户；不清楚就写不清楚）
- 划分：（哪些是 train、dev、test；没有就写无）
- 标注格式：（标注文件名和每个字段的含义）
- 与已登记数据的关系：（是否某个 dataset_id@version 的新版本或子集；没有就写无）
```

来源和授权从文件里看不出来，只能由提交人说明；写不清楚的请求会在任务里被追问，不会按猜测入库。

## 入库：AI 执行

由能访问数据盘的开发机上的 AI 按任务处理（Projects 的执行助手目前跑在访问不到数据盘的服务器上）。每一步的结果写进任务评论。

1. **核对请求**：字段齐全。来源、授权、划分不清楚的，在任务里问提交人，不猜。
2. **取数据**：把待入库目录 `ab pull` 到 `/workspace/data/datasets/<dataset_id>/source/`；已在 `/workspace` 下的数据按[数据组织规范](../reference/data-organization.md)放到同样位置。待入库目录只读，不改不删。
3. **登记**：按[数据声明格式](../../catalog/README.md)和[数据组织规范](../reference/data-organization.md)生成清单、写声明，`root_alias` 用 `dataset_id`。来源和授权写进 `provenance`，并写全[来源声明](../../catalog/README.md#来源声明五项必填)五项；评测数据声明 `provenance.holdout`，训练数据声明 `provenance.source_keys`；由别的数据造出来的写 `provenance.build`。
4. **检查**：在数据机器上跑 `check-registration`；训练数据做同句检查，确认和评测集不重叠；运行 `generate-overview`，并在 `docs/datasets/` 写数据说明。
5. **提合并请求**：写清来源、条数、时长和检查结果，把链接贴回任务，由数据负责人审核合并。
6. **同步数据盘注册表**。`/workspace/data/registry/` 可能有仓库里没有的登记。按合入提交核对本次差异，避免整表覆盖。
   - 备份受影响的文件，在注册表副本里只合入本次变更，包括必要的 `roots.json` 别名。
   - 仓库的 `catalog/provenance-undeclared.txt` 只减不增。CI 与合并请求的目标提交或主干推送前的提交逐项比对，等量替换也会失败。补同步存量版本时，若主干清单仍有对应的 `dataset_id@version`，将这一行一并同步到注册表。给旧版本补齐来源时，同步删除对应行。
   - 用同一版工具在修改前后分别运行 `audio-data-contract validate-catalog catalog`，逐项核对问题。再在修改后的副本里运行 `audio-data-contract check-registration catalog <dataset_id> <version> --roots roots.json`。有新增问题或目标版本检查失败就停止。已有问题单独记录，不能只比较数量或写成全部通过。
   - 写回前确认原文件与备份一致，有并发变动就用最新副本重做。写回后在 `/workspace/data/registry/` 复查上述两项。对已登记到 AmphionEval 的评测集，按 `ae eval-sets show <名称>@<版本>` 的映射从发布目录逐组读取，核对版本和记录数。
   - 复查失败时核对并回退本次差异，保留其他人的更改。在任务里记下合入提交、备份位置和检查结果。
7. **备份数据**。注册表同步后，新目录由 [COS 镜像](cos-mirror.md)下一轮自动上传到正式备份区。被评测集引用的数据集还要按[评测集数据镜像](eval-data-mirror.md)推送，并把 `ab-datasets.json` 和声明放在同一个合并请求里。
8. **清理**：版本出现在 `catalog/backups/ab-mirror.json` 或 `ab-datasets.json` 后，待入库目录再保留 14 天，然后用 `ab rm` 删除；在任务里记录并关闭任务。
