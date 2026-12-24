"""SPIKE ONLY: cache line text plus word- and character-level boxes from the recogniser alignment."""
import json, pathlib, sys, cv2, numpy as np
from rapidocr import RapidOCR
corpus, models, out, v = sys.argv[1:5]
o = RapidOCR(params={"Det.model_path": f"{models}/multi_PP-OCRv6_det_{sys.argv[5]}.onnx", "Rec.model_path": f"{models}/multi_PP-OCRv6_rec_small.onnx", "Global.log_level": "error", "Global.text_score": 0.0,
                     "Global.return_word_box": True, "Global.return_single_char_box": True, "EngineConfig.onnxruntime.intra_op_num_threads": 2, "EngineConfig.onnxruntime.inter_op_num_threads": 1})
res = {}
for i in range(6):
    im = cv2.imdecode(np.fromfile(f"{corpus}/{i}_{v}.png", np.uint8), 0); r = o(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR))
    res[f"{i}_{v}"] = [] if r.boxes is None else [dict(t=t, q=np.asarray(b).tolist(), s=float(s), c=[[c[0], np.asarray(c[2]).tolist()] for c in w if c[2] is not None]) for t, b, s, w in zip(r.txts, r.boxes, r.scores, r.word_results)]
pathlib.Path(out).write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); k = next(iter(res)); print(v, sum(map(len, res.values())), "lines; sample:", res[k][1]["t"][:40], res[k][1]["c"][:2])
