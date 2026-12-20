"""
Kịch bản kiểm thử tải (Load / Concurrency Test) cho 3 endpoint trọng tâm:
/, /search/, /health/ sử dụng ThreadPoolExecutor và HTTP GET thực tế.
(Tuần 9: Phạm Hoàng Thái Tuấn).

Chạy:
    python scripts/load_test_week9.py --base-url http://127.0.0.1:8000 --requests 60 --concurrency 10
"""
import argparse
import statistics
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed


def _hit(url: str, timeout: float = 10.0):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            resp.read()
            code = resp.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception:
        code = 0
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return code, elapsed_ms


def run_endpoint(base_url: str, path: str, total_requests: int, concurrency: int):
    url = base_url.rstrip('/') + path
    latencies = []
    ok_count = 0
    err_count = 0

    t_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(_hit, url) for _ in range(total_requests)]
        for fut in as_completed(futures):
            code, ms = fut.result()
            latencies.append(ms)
            if code == 200:
                ok_count += 1
            else:
                err_count += 1
    total_sec = time.perf_counter() - t_start

    latencies.sort()
    p50 = statistics.median(latencies)
    p95_idx = min(len(latencies) - 1, max(0, int(len(latencies) * 0.95) - 1))
    p95 = latencies[p95_idx]
    avg = statistics.mean(latencies)
    rps = total_requests / total_sec if total_sec > 0 else 0.0

    return {
        'path': path,
        'total': total_requests,
        'concurrency': concurrency,
        'ok': ok_count,
        'errors': err_count,
        'total_sec': total_sec,
        'rps': rps,
        'avg_ms': avg,
        'p50_ms': p50,
        'p95_ms': p95,
        'max_ms': latencies[-1],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', default='http://127.0.0.1:8000')
    parser.add_argument('--requests', type=int, default=60)
    parser.add_argument('--concurrency', type=int, default=10)
    args = parser.parse_args()

    endpoints = ['/', '/search/', '/health/']
    print(f"Load Test Target: {args.base_url} | Requests/endpoint={args.requests} | Concurrency={args.concurrency}")
    print("-" * 92)
    for ep in endpoints:
        r = run_endpoint(args.base_url, ep, args.requests, args.concurrency)
        print(
            f"{r['path']:<10} | OK={r['ok']}/{r['total']} Err={r['errors']} | "
            f"RPS={r['rps']:6.2f} | avg={r['avg_ms']:6.1f}ms | "
            f"p50={r['p50_ms']:6.1f}ms | p95={r['p95_ms']:6.1f}ms | max={r['max_ms']:6.1f}ms"
        )


if __name__ == '__main__':
    main()
