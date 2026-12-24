"""SPIKE ONLY: keep an ONNX Runtime session alive for 16 seconds so its network connections can be watched."""
import sys, time, os
import onnxruntime as ort, numpy as np
s = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
i = s.get_inputs()[0]
for _ in range(3): s.run(None, {i.name: np.zeros((1,3,48,320), np.float32)})
print("ready", os.getpid(), flush=True); time.sleep(16)
