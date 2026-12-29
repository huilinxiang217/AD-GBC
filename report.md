[第一阶段相关研究进展综述](Web-upload/related_work.md)

# AD-GBC 区域特征回传的四种实现
人工智能开源软件开发与管理 · 阶段报告 | 2026-12-23

[CVPR 2026 主会论文](https://openaccess.thecvf.com/content/CVPR2026/html/Shen_AD-GBC_Anisotropic_Granular-Ball_Skip-Connection_Refiner_for_UNet-Based_Medical_Image_Segmentation_CVPR_2026_paper.html) · [首次模型提交](https://github.com/SiaShen-dot/AD-GBC/commit/678e5e778e84cb5dcc0ce70bf895e98919d1c5d7) · [实验日志](Web-upload/evidence/run.json) · [查新记录](Web-upload/evidence/search.md)

Shen、Zhao、Feng 的 AD-GBC 研究 U-Net 跳跃连接中如何传递区域信息。CVPR 属于 CCF-A。模型文件首次提交于 2026-05-30。上游 SiaShen-dot/AD-GBC，MIT，基准提交 25abdcae0947c893320a344eda20b9606abbc79e。截图可辨的 25 项中，MobileSAMv2 偏重提示分割加速，本文研究原型几何和像素回传。仍需核对完整登记表。

## 问题与方法
点原型或各维共用一个半径难以刻画沿不同方向伸展的特征分布。作者为每个中心学习逐维尺度，再按像素到中心的缩放距离分配权重。训练时用 Wasserstein 多样性约束避免中心趋同，用观测方差约束尺度。

```mermaid
flowchart LR
A[编码特征] --> B[创新一 逐维尺度距离] --> C[软归属]
C --> D[论文 式4图内聚合] --> E[式5广播]
C --> F[仓库 直接回传学习中心]
D --> G[课程扩展 质量归一或收缩]
G --> E
E --> H[残差融合与卷积]
F --> H
H --> I[解码掩膜]
B -.-> J[创新二 多样性与尺度正则]
```

## 公式与实现
以本地提交 893da52 为准，A 为 archs_GBC.py，L 为 losses.py。

|公式|文件行号|实现说明|
|---|---|---|
|1|A43–45|投影与展平|
|2|A48–54|除以正尺度后求平方距离|
|3|A56|负距离按区域维 softmax|
|4|A62|新增，归属矩阵转置乘像素特征|
|5|A69–70|新增，像素从图内区域取回特征。原 A58 直接乘学习中心|
|6|A72–76|投影回原维度、残差相加和卷积|
|7|无对应训练分支|文中讨论的余弦多样性基线|
|8|L42–84|Wasserstein 多样性|
|9–10|L102–137|经验方差与尺度一致性，代码 MSE 同时平均特征维度|
|11|L156–190|任务损失加两项正则|

## 从 VS Code 运行
下载整个 Fork，先将 Web-upload 内全部内容复制到项目根目录并覆盖同名文件，使实验代码与上游依赖位于同一目录。直接打开 offline.html 可看快照。安装 Python 3.12 后在终端运行下列命令。网页仅依赖标准库，访问 http://127.0.0.1:8501 ，停止用 Ctrl+C。搜索只填英文公开关键词，不上传影像。

```sh
python app.py
```

另开终端，在独立 Python 环境中执行下列命令。首行适用于 Linux/Windows CPU。demo.py 使用仓库 inputs/busi 中的 malignant (210) 和对应掩膜。重新运行会覆盖实验日志与图，重启网页刷新快照。

```sh
python -m pip install torch==2.16.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r course.txt
python demo.py
python agent.py
```

## 实验与限制
CPU，Rolling-UNet-S，96×96，随机种子 42，Adam 0.003，40 步，两个正则权重均为 0.01。预测 logits 大于零记为前景。同一张图训练和检查，仅验证梯度和流程，不能与论文测试集比较。

![输入、标注、原码、公式、均值、收缩](Web-upload/evidence/masks.png)

|路径|训练图 Dice|
|---|---:|
|仓库学习中心|0.9460|
|按式4–5求和广播|0.8205|
|除以区域归属总量|0.8978|
|向学习中心收缩|0.8112|

假设低支持区域的加权均值更容易受噪声影响。记区域权重和为 m，加权特征和为 S，中心为 c，平均每区像素数为 p=N/K。用 (S+p c)/(m+p) 回传，弱支持区域更依赖 c。没有新增参数。本例归一化比求和高 0.0773，收缩反而低于归一化，不能声称提升。需在独立数据上扫描 p 的倍率及重复种子。公式路径仅替换回传，未复现整篇训练协议。

## 查新与决策
本地规则型 Agent 先在 Europe PMC 以领域和 prototype 查询，检查前 12 条题名中的 adaptive、confidence 等信号，决定收窄到加权、收缩、原型细化或拓宽到聚合与更新。第二轮零命中会放宽条件。读取实验排名决定建议，记录每轮查询和链接。首轮 63 条，第二轮 2 条。两项分别涉及少样本对抗训练和弱监督甲状腺超声分割，题名不足以判断是否已有相同估计式。下一步应核对全文、其他数据库和中英文专利。这里没有证明专利新颖性。

![运行截图](Web-upload/evidence/ui.png)

## 完整验证计划
按上游 README 获取完整 BUSI，核对授权、处理多掩膜并固定不泄漏的病例划分。先复现作者配置，再固定骨干、划分和预算做四组比较，报告独立 Dice、IoU 和边界误差。若后续迁移至 PAS，先核对输入维度和标注定义，单独评估小区域漏分。当前未使用 PAS 数据。

Git 使用 course 分支，执行 git log --oneline 查看记录。发布前核对登记、数据再分发许可和课程页面，Fork 后保留原作者声明，上传自己的分支并将报告链接放在默认分支。第一阶段提交至个人 Fork。
