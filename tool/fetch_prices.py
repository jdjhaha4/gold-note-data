"""KRX 금 시세(금융위원회_일반상품시세정보)를 받아 금노트 시세 JSON을 만든다.

사용법:
  python tool/fetch_prices.py OUT.json [--days 560]
서비스키는 환경변수 DATA_GO_KR_API_KEY에서 읽는다(파일·화면에 출력하지 않음).
결과 형식: {"updated": ISO, "source": ..., "item": "금 99.99_1Kg", "items": [["20261204", 198450], ...]} (오래된 순)
GitHub Actions(gold-note-data 저장소)와 앱 내장 스냅샷(assets/prices_seed.json)에 같이 쓴다.
"""
import datetime as dt, json, os, sys, urllib.parse, urllib.request

URL = 'https://apis.data.go.kr/1160100/GetGeneralProductInfoService_V2/getGoldPriceInfo_V2'
KST = dt.timezone(dt.timedelta(hours=9))


def fetch(key, begin):
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({'serviceKey': key, 'resultType': 'json', 'numOfRows': 1000, 'pageNo': page, 'beginBasDt': begin})
        with urllib.request.urlopen(f'{URL}?{q}', timeout=30) as r:
            body = json.loads(r.read().decode('utf-8'))['response']['body']
        items = body.get('items', {}).get('item', [])
        if isinstance(items, dict):
            items = [items]
        rows += items
        if page * 1000 >= int(body.get('totalCount', 0)) or not items:
            return rows
        page += 1


def main():
    args = sys.argv[1:]
    days = 560
    if '--days' in args:
        i = args.index('--days'); days = int(args[i + 1]); del args[i:i + 2]
    out = args[0]
    key = os.environ['DATA_GO_KR_API_KEY'].strip()
    begin = (dt.datetime.now(KST) - dt.timedelta(days=days)).strftime('%Y%m%d')
    rows = fetch(key, begin)
    pts = {}
    for r in rows:
        name = str(r.get('itmsNm', '')).replace(' ', '').upper()
        if str(r.get('srtnCd')) == '04020000' or ('99.99' in name and '1KG' in name and '미니' not in name):
            v = int(str(r['clpr']).replace(',', ''))
            if v > 0:
                pts[str(r['basDt'])] = v
    if len(pts) < 5:
        sys.exit(f'시세가 너무 적어요: {len(pts)}건 (전체 {len(rows)}건)')
    data = {
        'updated': dt.datetime.now(KST).isoformat(timespec='seconds'),
        'source': '금융위원회_일반상품시세정보(공공데이터포털), KRX 금시장 종가',
        'item': '금 99.99_1Kg',
        'items': [[d, pts[d]] for d in sorted(pts)],
    }
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    last = data['items'][-1]
    print(f'{len(pts)}건 저장 → {out} (마지막 {last[0]} {last[1]:,}원/g)')


if __name__ == '__main__':
    main()
