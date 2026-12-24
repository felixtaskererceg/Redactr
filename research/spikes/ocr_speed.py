"""SPIKE ONLY: isolated OCR speed. One warm-up page, then n timed pages. usage: ocr_speed.py corpus models det rec threads n"""
import sys, time, cv2, numpy as np, psutil
from rapidocr import RapidOCR
corpus, models, det, rec, th, n = sys.argv[1:7]; n = int(n)
o = RapidOCR(params={"Det.model_path": f"{models}/multi_PP-OCRv6_det_{det}.onnx", "Rec.model_path": f"{models}/multi_PP-OCRv6_rec_{rec}.onnx", "Global.log_level": "error",
                     "EngineConfig.onnxruntime.intra_op_num_threads": int(th), "EngineConfig.onnxruntime.inter_op_num_threads": 1})
ims = [cv2.cvtColor(cv2.imdecode(np.fromfile(f"{corpus}/{i}_scan300.png", np.uint8), 0), cv2.COLOR_GRAY2BGR) for i in range(6)]
o(ims[0]); t = time.perf_counter(); e = np.zeros(3)
for k in range(n):
    r = o(ims[k % 6]); e += [x or 0 for x in r.elapse_list]
dt = (time.perf_counter()-t)/n; m = psutil.Process().memory_info()
print(f"det={det:<7} rec={rec:<7} threads={th}: {dt:5.2f} s/page (det {e[0]/n:.2f} orient {e[1]/n:.2f} rec {e[2]/n:.2f})  {60/dt:5.1f} pages/min  20,000 pages = {20000*dt/3600:5.1f} h   peak RAM {m.peak_wset/1e6:.0f} MB")
