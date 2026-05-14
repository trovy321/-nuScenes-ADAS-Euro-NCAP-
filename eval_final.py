import json, os
from nuscenes.nuscenes import NuScenes
from nuscenes.eval.detection.config import config_factory
from nuscenes.eval.detection.evaluate import DetectionEval
from nuscenes.eval.detection.utils import category_to_detection_name
from nuscenes.utils.splits import create_splits_scenes

print("加载数据...", flush=True)
nusc = NuScenes(version='v1.0-mini', dataroot=os.path.expanduser("~/桌面"), verbose=False)
print(f"总样本数: {len(nusc.sample)}", flush=True)

mini_val_scenes = create_splits_scenes()['mini_val']
print(f"mini_val 场景: {mini_val_scenes}")

mini_val_tokens = set()
for scene in nusc.scene:
    if scene['name'] in mini_val_scenes:
        token = scene['first_sample_token']
        while token:
            mini_val_tokens.add(token)
            token = nusc.get('sample', token)['next']
print(f"mini_val 样本数: {len(mini_val_tokens)}", flush=True)

results = {}
skipped = 0
for sample_token in sorted(mini_val_tokens):
    sample = nusc.get('sample', sample_token)
    frame_preds = []
    for ann_token in sample['anns']:
        ann = nusc.get('sample_annotation', ann_token)
        det_name = category_to_detection_name(ann['category_name'])
        if det_name is None:
            skipped += 1
            continue
        vel = nusc.box_velocity(ann_token)
        velocity = list(vel[:2]) if vel is not None else [0.0, 0.0]
        pred = {
            "sample_token": sample_token,
            "translation": list(ann['translation']),
            "size": list(ann['size']),
            "rotation": list(ann['rotation']),
            "velocity": velocity,
            "detection_name": det_name,
            "detection_score": 1.0,
            "attribute_name": ""
        }
        frame_preds.append(pred)
    if frame_preds:
        results[sample_token] = frame_preds

total_preds = sum(len(v) for v in results.values())
print(f"预测总框数: {total_preds}, 跳过非检测类别: {skipped}")

os.makedirs("./eval_results", exist_ok=True)
results_file = "./eval_results/results.json"

# 关键修正：增加 meta 字段
submission = {
    "results": results,
    "meta": {
        "use_camera": True,
        "use_lidar": True,
        "use_radar": False,
        "use_map": False,
        "use_external": False
    }
}

with open(results_file, 'w') as f:
    json.dump(submission, f)
print(f"预测文件已保存至: {results_file}")

cfg = config_factory('detection_cvpr_2019')
eval_engine = DetectionEval(nusc, config=cfg, result_path=results_file,
                            eval_set='mini_val', output_dir="./eval_results")
print("开始评估，请等待...", flush=True)
eval_engine.main(plot_examples=0)

metrics_path = "./eval_results/metrics_summary.json"
if os.path.exists(metrics_path):
    with open(metrics_path, 'r') as f:
        metrics = json.load(f)
    print("\n========== 评估结果汇总 ==========")
    print(f"mAP: {metrics['mean_ap']:.4f}")
    print(f"NDS: {metrics['nd_score']:.4f}")
    print("各指标详情:")
    for k, v in metrics.items():
        if isinstance(v, (int, float)):
            print(f"  {k}: {v:.4f}")
else:
    print("评估完成，但未找到 metrics_summary.json，请检查控制台输出。")
