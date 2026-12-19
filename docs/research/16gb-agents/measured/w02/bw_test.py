"""Attempt to measure GPU memory bandwidth + decode-rate on this PC.

RESULT ON THIS MACHINE: FAILED. torch is 2.12.1+cpu (no CUDA build) and no
nvcc is present, so this script cannot run any GPU kernel. The traceback is
kept in bw_test.out.txt as the evidence for the M2 note that local compute
measurement was blocked by the toolchain, not by the GPU.
"""
import torch, time, json

out = {}
dev = "cuda"
name = torch.cuda.get_device_name(0)
tot = torch.cuda.get_device_properties(0).total_memory
free_b, tot_b = torch.cuda.mem_get_info()
out["gpu_name"] = name
out["torch"] = torch.__version__
out["cuda"] = torch.version.cuda
out["total_mib"] = round(tot / 1024**2, 1)
out["free_before_alloc_mib"] = round(free_b / 1024**2, 1)
out["reserved_by_torch_ctx_mib"] = round((tot_b - free_b) / 1024**2, 1)


def bw(nbytes, iters=20):
    n = nbytes // 2
    a = torch.empty(n, dtype=torch.float16, device=dev)
    b = torch.empty(n, dtype=torch.float16, device=dev)
    a.fill_(1.0)
    for _ in range(3):
        b.copy_(a)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(iters):
        b.copy_(a)
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0
    return (2 * nbytes * iters) / dt / 1e9, a, b


results = []
for sztxt, nbytes in [("256MiB", 256 * 1024**2), ("1GiB", 1024**3), ("2GiB", 2 * 1024**3)]:
    gbs, a, b = bw(nbytes)
    results.append({"size": sztxt, "copy_GBps_effective": round(gbs, 1)})
    del a, b
    torch.cuda.empty_cache()
out["memcpy_bandwidth"] = results

per_tok = 2 * 32 * 8 * 128 * 2
out["kv_bytes_per_token_llama31_8b_bf16"] = per_tok
for ctx in (32768, 65536, 131072):
    try:
        kv = torch.empty(32 * ctx * 8 * 128, dtype=torch.bfloat16, device=dev)
        torch.cuda.synchronize()
        out[f"kv_alloc_ok_ctx{ctx}_GiB"] = round(kv.numel() * 2 / 1024**3, 2)
        del kv
        torch.cuda.empty_cache()
    except Exception as e:
        out[f"kv_alloc_fail_ctx{ctx}"] = str(e)[:120]

free_after, _ = torch.cuda.mem_get_info()
out["free_after_tests_mib"] = round(free_after / 1024**2, 1)

print(json.dumps(out, indent=2))
with open("docs/research/16gb-agents/measured/w02/bw_test.json", "w") as f:
    json.dump(out, f, indent=2)
