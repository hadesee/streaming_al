import time
import sys
from collections import defaultdict

# 구현된 모듈 불러오기
from data_load import create_data_stream
from bloomfilter import BloomFilter
from count_min_sketch import CountMinSketch

def get_actual_size(obj):
    """Python 객체의 메모리 사용량(Byte) 계산"""
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum([sys.getsizeof(v) for v in obj.values()]) + sum([sys.getsizeof(k) for k in obj.keys()])
    elif isinstance(obj, set) or isinstance(obj, list):
        size += sum([sys.getsizeof(i) for i in obj])
    return size

def run_comprehensive_experiments(file_path):
    print("🚀 [Step 0] Ground Truth 기준 데이터 수집 시작...")
    
    actual_set = set()
    actual_counts = defaultdict(int)
    total_events = 0
    
    # GT 수집 및 시간 측정
    gt_start = time.time()
    for item in create_data_stream(file_path):
        total_events += 1
        actual_set.add(item)
        actual_counts[item] += 1
    gt_time = time.time() - gt_start
    
    unique_count = len(actual_set)
    mem_gt = get_actual_size(actual_set) + get_actual_size(actual_counts)
    
    print(f"✅ 수집 완료! (총 이벤트: {total_events:,}건 / 고유 상품: {unique_count:,}개)")
    print(f"   - 정답 데이터 구성 시간: {gt_time:.2f}초")
    print(f"   - 정답 데이터 메모리: {mem_gt:,} Bytes\n")

    fake_items = [f"FAKE_{i}" for i in range(1000)] # BF 오탐 테스트용 가짜 데이터

    # =================================================================
    # 1. Bloom Filter (BF) 통합 실험
    # =================================================================
    print("📊 [Step 1] Bloom Filter 파라미터별 성능 평가 (시간, 메모리, 정확도)...")
    bf_sizes = [3000, 10000, 30000]
    bf_hashes = [1, 3, 7]
    bf_results = []

    for m in bf_sizes:
        for k in bf_hashes:
            bf = BloomFilter(size=m, hash_count=k)
            
            start_time = time.time()
            for item in create_data_stream(file_path):
                bf.add(item)
            elapsed_time = time.time() - start_time
            
            # 성능 측정
            throughput = total_events / elapsed_time if elapsed_time > 0 else 0
            mem_bf = get_actual_size(bf.bit_array)
            mem_saving = 100 - (mem_bf / mem_gt * 100)
            
            fps = sum(1 for f in fake_items if bf.check(f) and f not in actual_set)
            fpr = (fps / len(fake_items)) * 100
            
            bf_results.append({
                "m": m, "k": k, "mem": mem_bf, "saving": mem_saving,
                "time": elapsed_time, "tps": throughput, "fpr": fpr
            })
            print(f"   - BF(m={m}, k={k}) 완료")

    # =================================================================
    # 2. Count-Min Sketch (CMS) 통합 실험
    # =================================================================
    print("\n📊 [Step 2] Count-Min Sketch 파라미터별 성능 평가 (시간, 메모리, 정확도)...")
    cms_widths = [1000, 5000, 10000]
    cms_depths = [2, 4, 8]
    cms_results = []

    for w in cms_widths:
        for d in cms_depths:
            cms = CountMinSketch(width=w, depth=d)
            
            start_time = time.time()
            for item in create_data_stream(file_path):
                cms.add(item)
            elapsed_time = time.time() - start_time
            
            # 성능 측정
            throughput = total_events / elapsed_time if elapsed_time > 0 else 0
            mem_cms = get_actual_size(cms.table)
            mem_saving = 100 - (mem_cms / mem_gt * 100)
            
            total_abs_error = 0
            total_rel_error = 0.0
            for key in actual_counts.keys():
                truth = actual_counts[key]
                estimate = cms.estimate(key)
                err = estimate - truth
                total_abs_error += err
                total_rel_error += (err / truth)
                
            mae = total_abs_error / unique_count
            mre = (total_rel_error / unique_count) * 100 # 상대오차 (%)
            
            cms_results.append({
                "w": w, "d": d, "mem": mem_cms, "saving": mem_saving,
                "time": elapsed_time, "tps": throughput, "mae": mae, "mre": mre
            })
            print(f"   - CMS(w={w}, d={d}) 완료")

    # =================================================================
    # 3. 마크다운 표 출력
    # =================================================================
    print("\n\n" + "="*95)
    print("📈 [최종 결과 1] Bloom Filter 성능 비교표")
    print("="*95)
    print(f"| {'크기(m)':<8} | {'해시(k)':<7} | {'시간(sec)':<9} | {'처리량(evt/s)':<13} | {'메모리(Bytes)':<13} | {'절감률(%)':<9} | {'FPR (%)':<8} |")
    print("-" * 95)
    for r in bf_results:
        print(f"| {r['m']:<8} | {r['k']:<7} | {r['time']:<9.2f} | {r['tps']:<13,.0f} | {r['mem']:<13,} | {r['saving']:<9.2f} | {r['fpr']:<8.2f} |")

    print("\n" + "="*105)
    print("📈 [최종 결과 2] Count-Min Sketch 성능 비교표")
    print("="*105)
    print(f"| {'너비(w)':<8} | {'깊이(d)':<7} | {'시간(sec)':<9} | {'처리량(evt/s)':<13} | {'메모리(Bytes)':<13} | {'절감률(%)':<9} | {'MAE (건)':<8} | {'상대오차(%)':<9} |")
    print("-" * 105)
    for r in cms_results:
        print(f"| {r['w']:<8} | {r['d']:<7} | {r['time']:<9.2f} | {r['tps']:<13,.0f} | {r['mem']:<13,} | {r['saving']:<9.2f} | {r['mae']:<8.2f} | {r['mre']:<9.2f} |")
    print("="*105)

if __name__ == "__main__":
    run_comprehensive_experiments('online_retail.csv')