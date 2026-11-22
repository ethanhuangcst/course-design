# 关键物料缺料预警专家构建说明

## 本压缩包含下列文件：

- `req.md`：提供给 WorkBuddy 构建专家的需求说明。
- `material-shortage-alert-seedfile.zip`：工作区种子文件（种子数据、报告模板等）。不需要手动操作，交由 WorkBuddy 处理即可（见下面步骤 2）。

## 构建步骤

1. 在 WorkBuddy 中召唤「智能体设计师Ethan」专家，并加载 expert-manager 技能，附上 req.md，发送提示词：按照 req.md 构建本地专家「关键物料缺料预警专家」。按引导确认专家定义草稿和保存路径。
2. 在同一对话中上传 `material-shortage-alert-seedfile.zip`，发送提示词：将上传的专家工作目录种子文件解压到本地专家工作目录，并把专家定义中的运行命令指向解压出的真实路径。
3. 按照引导完成本地专家的构建