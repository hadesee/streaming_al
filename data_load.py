import csv

def create_data_stream(file_path):
    """
    CSV 파일에서 상품 코드(StockCode)를 한 줄씩 읽어 반환하는 제너레이터 함수.
    전체 데이터를 리스트에 담지 않으므로 메모리 사용량이 O(1)에 가깝습니다.
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            stock_code = row.get('StockCode', '').strip()
            # 빈 값이나 취소된 주문(C로 시작하는 코드)은 제외할 수 있습니다.
            if stock_code and not stock_code.startswith('C'):
                yield stock_code

# [테스트용 코드] 
stream = create_data_stream('online_retail.csv')
print(next(stream)) # 첫 번째 아이템 출력 확인