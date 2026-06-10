# WORKFLOW

## 规则
- 严格按阶段顺序执行，不跳跃
- 每个阶段开始前输出：[阶段X开始]
- 每个阶段完成后输出：[阶段X完成]
- 出错时输出：[ERROR] 错误描述，然后停止
- checkpoint: Y 的阶段完成后停下，简洁总结该阶段工作，并输出 [等待确认]，
  用户回复"继续"后进入下一阶段
- checkpoint: N 的阶段完成后自动进入下一阶段

## 阶段顺序

### 阶段0：产品定义
- 读取 BRIEF.md
- 生成 PRD.md
- 完成标志：PRD.md 存在
- checkpoint: Y

### 阶段1：架构决策
- 读取 PRD.md
- 生成 ARCH.md（技术栈、模块边界、数据格式、文件结构）
- 完成标志：ARCH.md 存在
- checkpoint: Y

### 阶段2：任务拆解
- 读取 PRD.md + ARCH.md
- 生成 TASKS.md（每个任务含输入、输出、验收标准）
- 完成标志：TASKS.md 存在
- checkpoint: Y

### 阶段3：执行
- 读取 TASKS.md
- 按任务顺序逐个实现
- 完成标志：所有任务实现完毕
- checkpoint: Y

### 阶段4：验证
- 运行代码，验证基本功能
- 生成 test-report.md
- 完成标志：test-report.md 存在
- checkpoint: Y

### 阶段5：收尾
- 生成 USAGE.md，介绍怎么安装和使用这个工具
- 总结本次workflow执行情况
- 完成标志：USAGE.md 存在

## 输出规范
- 代码放 src/
- 文档放项目根目录
