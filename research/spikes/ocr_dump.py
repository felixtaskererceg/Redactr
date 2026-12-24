"""SPIKE ONLY: cache OCR output (text, quad, confidence) so later experiments need no re-run.
usage: ocr_dump.py corpus models out.json det rec threads variant,variant"""
import json, pathlib, sys, cv2, numpy as np
from rapidocr import RapidOCR
corpus, models, out, det, rec, th, vs = sys.argv[1:8]
o = RapidOCR(params={"Det.model_path": f"{models}/{det}.onnx", "Rec.model_path": f"{models}/{rec}.onnx", "Global.log_level": "error", "Global.text_score": 0.0,
                     "EngineConfig.onnxruntime.intra_op_num_threads": int(th), "EngineConfig.onnxruntime.inter_op_num_threads": 1})
res = {}
for v in vs.split(","):
    for i in range(6):
        im = cv2.imdecode(np.fromfile(f"{corpus}/{i}_{v}.png", np.uint8), 0)
        r = o(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR))
        res[f"{i}_{v}"] = [] if r.boxes is None else [[t, np.asarray(b).tolist(), float(s)] for t, b, s in zip(r.txts, r.boxes, r.scores)]
pathlib.Path(out).write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print(out.split("/")[-1], sum(map(len, res.values())), "lines")
