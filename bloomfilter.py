import hashlib
import math

class BloomFilter:
    def __init__(self, size, hash_count):
        self.size = size
        self.hash_count = hash_count
        # 실제 환경에서는 bitarray 라이브러리를 쓰지만, 여기서는 이해를 위해 리스트 사용
        self.bit_array = [0] * size 

    def _hash(self, item, seed):
        """항목과 시드값을 조합하여 해시값을 생성하고 배열 인덱스로 변환"""
        h = hashlib.md5((str(item) + str(seed)).encode()).hexdigest()
        return int(h, 16) % self.size

    def add(self, item):
        for i in range(self.hash_count):
            index = self._hash(item, i)
            self.bit_array[index] = 1 # 비트를 1로 켬

    def check(self, item):
        for i in range(self.hash_count):
            index = self._hash(item, i)
            if self.bit_array[index] == 0:
                return False # 하나라도 0이면 절대 포함되어 있지 않음(100% 보장)
        return True # False Positive(오탐) 가능성 존재