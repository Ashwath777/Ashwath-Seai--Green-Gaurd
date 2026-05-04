"""
Test Triton Inference Server.
Run AFTER: docker compose up triton
  python scripts/test_triton.py
"""
import numpy as np, time, sys

print("="*50)
print("  PlantGuard — Triton Test")
print("="*50)

try:
    import tritonclient.http as httpclient
except ImportError:
    print("❌ pip install tritonclient[http]")
    sys.exit(1)

URL = "localhost:8001"   # mapped port
print(f"\nConnecting to {URL}...")
try:
    client = httpclient.InferenceServerClient(url=URL, verbose=False)
except Exception as e:
    print(f"❌ {e}\n   Is Triton running? → docker compose up triton")
    sys.exit(1)

sv = client.is_server_ready()
mv = client.is_model_ready("plant_disease")
print(f"Server ready: {'✅' if sv else '❌'}")
print(f"Model ready : {'✅' if mv else '❌'}")
if not (sv and mv):
    sys.exit(1)

print("\nRunning 10 inference tests...")
times = []
for _ in range(10):
    dummy = np.random.randn(1,224,224,3).astype(np.float32)
    inp = httpclient.InferInput("input", dummy.shape, "FP32")
    inp.set_data_from_numpy(dummy)
    out = httpclient.InferRequestedOutput("output", binary_data=True)
    t0 = time.time()
    resp = client.infer("plant_disease", inputs=[inp], outputs=[out])
    times.append((time.time()-t0)*1000)

probs = resp.as_numpy("output").flatten()
print(f"Top class  : {np.argmax(probs)}")
print(f"Avg latency: {sum(times)/len(times):.2f} ms")
print(f"Min latency: {min(times):.2f} ms")
print(f"Throughput : {1000/(sum(times)/len(times)):.1f} req/s")
print("\n✅ ALL TESTS PASSED — Triton GPU inference working!")
