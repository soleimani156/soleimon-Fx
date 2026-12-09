#!/usr/bin/env python3
"""
Soleimon FX — موتور داده برای GitHub Actions
هر ۱۵ دقیقه اجرا می‌شود، data.json را به‌روز می‌کند و commit می‌زند.

بدون وابستگی خارجی (فقط stdlib).
"""
import json, time, urllib.request, urllib.parse, os, sys
from datetime import datetime, timezone

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

SYMBOLS = {
    'XAUUSD': {'src': 'yahoo', 'code': 'GC=F',     'dec': 2},
    'EURUSD': {'src': 'yahoo', 'code': 'EURUSD=X', 'dec': 5},
    'GBPUSD': {'src': 'yahoo', 'code': 'GBPUSD=X', 'dec': 5},
    'USDJPY': {'src': 'yahoo', 'code': 'USDJPY=X', 'dec': 3},
    'BTCUSD': {'src': 'bybit', 'code': 'BTCUSDT',  'dec': 0},
    'ETHUSD': {'src': 'bybit', 'code': 'ETHUSDT',  'dec': 2},
    'NAS100': {'src': 'yahoo', 'code': '^NDX',     'dec': 2},
}

TFS = [
    ('1d',  '1d',  '6mo', 'D'),
    ('4h',  '4h',  '1mo', '240'),
    ('1h',  '1h',  '5d',  '60'),
    ('30m', '30m', '5d',  '30'),
    ('15m', '15m', '5d',  '15'),
    ('5m',  '5m',  '1d',  '5'),
]


def get(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(
                url, headers={'User-Agent': UA, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(2 + i * 2)
    raise last


def yahoo(code, iv, rng):
    u = (f'https://query1.finance.yahoo.com/v8/finance/chart/'
         f'{urllib.parse.quote(code, safe="")}?interval={iv}&range={rng}'
         f'&includePrePost=false')
    d = json.loads(get(u))
    res = d['chart']['result'][0]
    q = res['indicators']['quote'][0]
    rows = []
    for i, t in enumerate(res['timestamp']):
        o, h, l, c = q['open'][i], q['high'][i], q['low'][i], q['close'][i]
        if None in (o, h, l, c):
            continue
        if o == h == l == c:      # کندل مسطح — حذف
            continue
        rows.append([t, round(o, 6), round(h, 6), round(l, 6), round(c, 6)])
    return rows


def bybit(code, iv, tries=4):
    u = (f'https://api.bybit.com/v5/market/kline?category=spot'
         f'&symbol={code}&interval={iv}&limit=200')
    last = None
    for i in range(tries):
        try:
            d = json.loads(get(u, tries=2))
            if d.get('retCode') != 0:
                raise RuntimeError(d.get('retMsg'))
            lst = list(reversed(d['result']['list']))
            if not lst:
                raise RuntimeError('empty')
            return [[int(x[0]) // 1000, float(x[1]), float(x[2]),
                     float(x[3]), float(x[4])] for x in lst]
        except Exception as e:
            last = e
            time.sleep(3 + i * 2)
    raise last


def main():
    out = {'generated': int(time.time()), 'symbols': {}}
    errors = []

    for sym, meta in SYMBOLS.items():
        tf = {}
        for tag, iv, rng, biv in TFS:
            try:
                tf[tag] = (bybit(meta['code'], biv)
                           if meta['src'] == 'bybit'
                           else yahoo(meta['code'], iv, rng))
                time.sleep(0.35)
            except Exception as e:
                tf[tag] = []
                errors.append(f'{sym}/{tag}: {type(e).__name__}')
        got = sum(1 for v in tf.values() if v)
        print(f'{sym:<8} {got}/6 تایم‌فریم')
        out['symbols'][sym] = {
            'label': sym, 'src': meta['src'],
            'code': meta['code'], 'dec': meta['dec'], 'tf': tf,
        }

    out['errors'] = errors[:20]
    out['utc'] = datetime.now(timezone.utc).isoformat(timespec='seconds')

    target = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
    with open(target, 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))

    size = os.path.getsize(target)
    print(f'\n✅ نوشته شد: {target} ({size/1024:.1f} KB)')
    print(f'   نمادهای موفق: {len([1 for s in out["symbols"].values() if any(s["tf"].values())])}/{len(SYMBOLS)}')
    if errors:
        print(f'   خطاها: {len(errors)}')


if __name__ == '__main__':
    main()