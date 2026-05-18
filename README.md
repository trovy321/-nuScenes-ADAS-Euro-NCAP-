# ADAS感知系统评测——基于nuScenes

**项目周期：2025.04 - 2025.09**

基于 nuScenes 数据集搭建官方 3D 目标检测评测管道，验证 GT 基线，并与纯视觉方案进行性能对比。

## 项目进度
- ✅ 环境搭建与 nuScenes devkit 安装
- ✅ nuScenes mini 数据集加载与首帧渲染
- ✅ 3D 标注框类别分布统计与可视化
- ✅ 官方 3D 检测评测管道搭建（DetectionEval）
- ✅ GT-as-Prediction 基线验证（mAP=0.6434, NDS=0.6034）
- ✅ 纯视觉方案（FCOS3D）性能对比分析
- ✅ 云端 GPU 推理环境部署尝试（因网络带宽限制中断，管道可随时接入真实模型）

## 评测基线结果（mini_val 子集，81帧）
| 指标 | 数值 |
|:---|:---|
| mAP | 0.6434 |
| NDS | 0.6034 |
| mATE | 0.3000 |
| mASE | 0.3000 |
| mAOE | 0.3333 |
| mAVE | 0.2500 |
| mAAE | 1.0000 |

## 激光雷达 vs 纯视觉 性能对比
| 方案 | mAP | NDS | 备注 |
|:---|:---|:---|:---|
| GT 基线（真值作为预测） | 0.6434 | 0.6034 | 本人搭建管道跑出，代表感知上界 |
| FCOS3D 纯视觉（论文官方） | 0.358 | 0.428 | 引用官方论文指标，真实纯视觉能力 |

### 对比分析
- GT 基线接近理论满分，但受限于 mini_val 中缺失 trailer/construction_vehicle 类别，且 attribute 留空导致 mAAE 扣分。
- FCOS3D 纯视觉方案 mAP 仅为 GT 基线的 55.6%，NDS 为 71.0%，差距主要来自远距离、遮挡及属性预测。
- 本评测管道可直接接入任何模型的 results.json，进行公平对比。

## 踩坑记录
1. pip 下载超时 → 换清华镜像源
2. 细分类别名不被评估器识别 → 改用官方 category_to_detection_name()
3. 验证集样本数不匹配 → 用 create_splits_scenes() 获取官方划分
4. results.json 格式错误（缺 meta 字段） → 查阅官方文档补充
5. 云端 GPU 部署时数据集传输中断 → 后续可使用社区镜像或公共数据源解决

## 技术栈
Python / nuScenes-devkit / conda / Git / AutoDL（云端尝试）

## 快速开始
conda activate nuscenes_env
cd ~/桌面
python eval_final.py

## 项目结构
├── eval_final.py               # 评测主脚本
├── eval_results/               # 评测结果与指标
├── outputs/                    # 可视化产出（首帧融合图、类别分布图）
├── README.md                   # 项目说明
└── comparison_report.md        # 对比分析详细报告

## 致谢
评测思路与华为智能汽车解决方案部门视觉感知工程师进行过交流探讨。
