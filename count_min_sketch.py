import hashlib
import math

class CountMinSketch:
    def __init__(self, width, depth):
        self.width = width
        self.depth = depth
        # depth(해시 함수 개수) x width(해시 테이블 크기) 배열 생성
        self.table = [[0] * width for _ in range(depth)]

    def _hash(self, item, seed):
        h = hashlib.sha256((str(item) + str(seed)).encode()).hexdigest()
        return int(h, 16) % self.width

    def add(self, item):
        for i in range(self.depth):
            index = self._hash(item, i)
            self.table[i][index] += 1

    def estimate(self, item):
        min_count = float('inf')
        for i in range(self.depth):
            index = self._hash(item, i)
            # 여러 해시 테이블 중 가장 작은 값을 반환 (충돌로 인한 노이즈 최소화)
            min_count = min(min_count, self.table[i][index])
        return min_count