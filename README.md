# gold-note-data

금노트 앱이 받아 가는 금 시세 데이터(`prices.json`)입니다.

- 출처: 금융위원회_일반상품시세정보 (공공데이터포털, https://www.data.go.kr/data/15094805/openapi.do), KRX 금시장 금 99.99_1Kg 종가(원/g)
- 이용허락범위: 저작자표시-비영리-변경금지
- 갱신: GitHub Actions가 평일 하루 2번 받아 옵니다.
- 형식: `{"updated": ISO 시각, "item": "금 99.99_1Kg", "items": [["yyyymmdd", 원/g], ...]}` (오래된 순)
