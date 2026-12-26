import os, json, re, requests, time, urllib.parse
from datetime import datetime as dt, timedelta, timezone
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHAT_ID = os.getenv('CHAT_ID')
VERSION = 'V17.1'

FALLBACK = {
  'DHK121': {'zh': '利息基金', 'cat': 'guarantee', 'price': None, 'chg': None, 'vs': None, 'date': '04/11/2026'},
  'SHK122': {'zh': '穩健基金', 'cat': 'guarantee', 'price': 17.349, 'chg': 0.45, 'vs': 0.63, 'date': '04/11/2026'},
  'SHK123': {'zh': '增長基金', 'cat': 'mixed', 'price': 26.636, 'chg': -0.27, 'vs': -2.53, 'date': '05/11/2026'},
  'SHK124': {'zh': '進取基金', 'cat': 'mixed', 'price': 29.638, 'chg': -0.26, 'vs': -3.39, 'date': '05/11/2026'},
  'SHK125': {'zh': '保守基金', 'cat': 'guarantee', 'price': 12.805, 'chg': 0.02, 'vs': 0.25, 'date': '05/11/2026'},
  'SHK126': {'zh': '香港股票基金', 'cat': 'stock', 'price': 23.392, 'chg': 3.41, 'vs': -3.24, 'date': '05/11/2026'},
  'SHK127': {'zh': '國際股票基金', 'cat': 'stock', 'price': 30.527, 'chg': -2.89, 'vs': -3.57, 'date': '05/11/2026'},
  'SHK128': {'zh': '亞太股票基金', 'cat': 'stock', 'price': 45.285, 'chg': 0.91, 'vs': -8.59, 'date': '04/11/2026'},
  'SHK129': {'zh': '歐洲股票基金', 'cat': 'stock', 'price': 19.361, 'chg': 2.52, 'vs': 2.79, 'date': '04/11/2026'},
  'SHK130': {'zh': '北美股票基金', 'cat': 'stock', 'price': 38.065, 'chg': 1.63, 'vs': -0.27, 'date': '04/11/2026'},
  'SHK131': {'zh': '日本股票基金', 'cat': 'stock', 'price': 29.477, 'chg': -1.17, 'vs': -3.37, 'date': '04/11/2026'},
  'SHK132': {'zh': '香港債券基金', 'cat': 'bond', 'price': 15.931, 'chg': 0.11, 'vs': 1.74, 'date': '04/11/2026'},
  'SHK133': {'zh': '國際債券基金', 'cat': 'bond', 'price': 15.362, 'chg': 0.48, 'vs': 1.92, 'date': '04/11/2026'},
  'SHK134': {'zh': '富達增長基金', 'cat': 'mixed', 'price': 40.041, 'chg': 0.89, 'vs': -4.67, 'date': '04/11/2026'},
  'SHK135': {'zh': '富達平穩增長基金', 'cat': 'mixed', 'price': 25.117, 'chg': 0.56, 'vs': -5.22, 'date': '04/11/2026'},
  'SHK136': {'zh': '中華威力基金', 'cat': 'stock', 'price': 34.549, 'chg': 1.22, 'vs': -10.97, 'date': '04/11/2026'},
  'SHK137': {'zh': '康健護理基金', 'cat': 'stock', 'price': 39.073, 'chg': 2.97, 'vs': 9.48, 'date': '04/11/2026'},
  'SHK138': {'zh': '智優逸退休基金', 'cat': 'mixed', 'price': 15.535, 'chg': 0.74, 'vs': 2.2, 'date': '04/11/2026'},
  'SHK140': {'zh': '2025退休基金', 'cat': 'target', 'price': 17.516, 'chg': 0.73, 'vs': 18.35, 'date': '04/11/2026'},
  'SHK141': {'zh': '2030退休基金', 'cat': 'target', 'price': 20.348, 'chg': 1.05, 'vs': 9.99, 'date': '04/11/2026'},
  'SHK142': {'zh': '2035退休基金', 'cat': 'target', 'price': 21.997, 'chg': 1.26, 'vs': 9.43, 'date': '04/11/2026'},
  'SHK143': {'zh': '2040退休基金', 'cat': 'target', 'price': 23.069, 'chg': 1.42, 'vs': 8.32, 'date': '04/11/2026'},
  'SHK144': {'zh': '2045退休基金', 'cat': 'target', 'price': 23.33, 'chg': 1.45, 'vs': 9.48, 'date': '04/11/2026'},
  'SHK145': {'zh': '恒指ESG基金', 'cat': 'stock', 'price': 14.293, 'chg': 1.84, 'vs': -3.73, 'date': '04/11/2026'},
  'SHK146': {'zh': '可持續亞太債券基金', 'cat': 'bond', 'price': 11.982, 'chg': 0.19, 'vs': 1.34, 'date': '04/11/2026'},
  'SHK147': {'zh': '人民幣債券基金', 'cat': 'bond', 'price': 13.03, 'chg': -0.04, 'vs': 0.44, 'date': '04/11/2026'},
  'SHK148': {'zh': '核心累積基金 DIS', 'cat': 'dis', 'price': 19.063, 'chg': 0.89, 'vs': 0.34, 'date': '04/11/2026'},
  'SHK149': {'zh': '65歲後基金 DIS', 'cat': 'dis', 'price': 12.382, 'chg': 0.45, 'vs': 1.33, 'date': '04/11/2026'},
  'SHK150': {'zh': '退休收益基金', 'cat': 'mixed', 'price': 9.202, 'chg': 0.56, 'vs': 1.35, 'date': '04/11/2026'},
}

DEBUG_LOGS = []
API_HITS = []

# P0 (2026-12-25, V17): DIS 喺宏利 API 入面唔叫 SHK148/SHK149，叫 DIS148/DIS149。
# 舊 code 只認 SHK/DHK，所以就算 API 已經返咗 23/12 真價，DIS 都會跌去 04/11 備援。
# 下面所有解析都要經呢個對照表，先至攞到 DIS 真價。
CODE_ALIASES = {'DIS148': 'SHK148', 'DIS149': 'SHK149'}

def normalise_code(raw):
    if not isinstance(raw, str):
        return None
    c = raw.strip().upper()
    return CODE_ALIASES.get(c, c)

def _fmt_api_date(s):
    # '2026-12-23' -> '23/12/2026'；唔係呢個格式就原樣返
    try:
        return dt.strptime(str(s)[:10], '%Y-%m-%d').strftime('%d/%m/%Y')
    except Exception:
        return str(s)

def _cumulative_map(cr):
    # API cumulativeReturns.periods: [{'period':'ytd','value':...}, {'period':'y1',...}]
    out = {}
    try:
        for p in (cr or {}).get('periods', []) or []:
            k = str(p.get('period', '')).lower()
            if k in ('ytd', 'y1', 'y3', 'y5', 'y10', 'm6'):
                out[k] = float(p.get('value'))
    except Exception:
        pass
    return out

def try_api_fetch():
    # 招式0: 直接打宏利 fundslist JSON API。平時 requests 會畀 Akamai 403，
    # 所以呢招只係試吓，唔得就交返畀 Playwright 喺瀏覽器入面截同一條 API。
    # 唔好因為呢度 403 就當成成個系統失敗。
    live = {}
    url = 'https://www.manulife.com.hk/bin/funds/fundslist?productLine=mpf&overrideLocale=zh_Hant_HK&productId=8'
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36', 'Accept-Language': 'zh-HK,zh;q=0.9,en;q=0.8', 'Accept': 'application/json, text/plain, */*', 'Referer': 'https://www.manulife.com.hk/zh-hk/individual/fund-price/mpf.html'}
    try:
        r = requests.get(url, headers=headers, timeout=15)
        DEBUG_LOGS.append('api direct ' + str(r.status_code) + ' len ' + str(len(r.text)))
        if r.status_code != 200 or 'Access Denied' in r.text:
            return live
        data = r.json()
        if not isinstance(data, list):
            return live
        for it in data:
            if not isinstance(it, dict):
                continue
            code = normalise_code(it.get('classId') or it.get('fundId'))
            if not code:
                continue
            nav = it.get('nav') or {}
            try:
                price = float(nav.get('price'))
            except Exception:
                continue
            if price <= 0:
                continue  # DHK121 利息基金價係 0，唔係 NAV，唔好當價用
            try:
                chg = float(nav.get('changePercent') or 0)
            except Exception:
                chg = 0.0
            entry = {'price': price, 'chg': chg, 'date': _fmt_api_date(nav.get('asOfDate') or ''), 'source': 'manulife_api'}
            entry.update(_cumulative_map(it.get('cumulativeReturns')))
            live[code] = entry
        if len(live) >= 15:
            API_HITS.append(url[:120])
        DEBUG_LOGS.append('api direct parsed ' + str(len(live)) + ' DIS148' + (' ok' if 'SHK148' in live else ' missing') + ' DIS149' + (' ok' if 'SHK149' in live else ' missing'))
    except Exception as e:
        DEBUG_LOGS.append('api direct fail ' + str(e)[:200])
    return live

def try_hkifa_fetch():
    # 第二來源：HKIFA DIS 參考組合指數（FTSE Russell），直接 requests 攞到，唔畀 Akamai 封。
    # 注意：呢個係參考組合指數，唔係宏利 SHK148/SHK149 嘅 NAV，絕對唔可以用嚟扮 NAV。
    # 只係用嚟對照 DIS 方向，同埋當宏利 DIS 抓唔到嗰陣，畀一個有日期嘅方向參考。
    out = {}
    try:
        r = requests.get('https://hkifa.org.hk/mpf/', headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
        DEBUG_LOGS.append('hkifa ' + str(r.status_code) + ' len ' + str(len(r.text)))
        if r.status_code != 200:
            return out
        t = r.text
        m_date = re.search(r'Daily Performance</h3>\s*<p[^>]*>Data as of\s*(\d{2}/\d{2}/\d{4})', t)
        if not m_date:
            DEBUG_LOGS.append('hkifa no daily date')
            return out
        date = m_date.group(1)
        def _section(name):
            m = re.search(re.escape(name) + r'.*?(?:Index value.*?(\d+\.\d+).*?Month to date return.*?([+-]?\d+\.\d+)%.*?Daily return.*?([+-]?\d+\.\d+)%)', t, re.S)
            if not m:
                return None
            return {'index': float(m.group(1)), 'mtd': float(m.group(2)), 'daily': float(m.group(3)), 'date': date}
        core = _section('Core Accumulation Fund (FRMPFCAF)')
        age = _section('Age 65 Plus Fund (FRMPFAPF)')
        if core and age:
            out = {'date': date, 'core': core, 'age65': age, 'source': 'hkifa_rp'}
            DEBUG_LOGS.append('hkifa parsed Core ' + str(core['index']) + ' ' + fmt(core['daily']) + '% Age65 ' + str(age['index']) + ' ' + fmt(age['daily']) + '% as of ' + date)
        else:
            DEBUG_LOGS.append('hkifa section parse fail core=' + str(bool(core)) + ' age=' + str(bool(age)))
    except Exception as e:
        DEBUG_LOGS.append('hkifa fail ' + str(e)[:200])
    return out

def fmt(v):
    if v is None:
        return '0.00'
    return '{:+.2f}'.format(v)

def parse_inner_text(text):
    out = {}
    # P0: 加 DIS，經 normalise_code 對照做 SHK148/SHK149
    pat1 = re.compile(r'\((SHK\d+|DHK\d+|DIS\d+)\)[^\d]{0,80}?(\d+\.\d+)\s*截至\s*(\d{2}/\d{2}/\d{4})\s*([+-]?\d+\.\d+)%', re.S)
    for m in pat1.finditer(text):
        code = normalise_code(m.group(1))
        out[code] = {'price': float(m.group(2)), 'chg': float(m.group(4)), 'date': m.group(3), 'source': 'manulife_auto'}
    if len(out) < 10:
        pat2 = re.compile(r'(SHK\d+|DHK\d+|DIS\d+)[\s\S]{0,60}?(\d+\.\d+)\s*截至\s*(\d{2}/\d{2}/\d{4})\s*([+-]?\d+\.\d+)%', re.S)
        for m in pat2.finditer(text):
            code = normalise_code(m.group(1))
            if code not in out:
                out[code] = {'price': float(m.group(2)), 'chg': float(m.group(4)), 'date': m.group(3), 'source': 'manulife_auto_v2'}
    return out

def try_proxy_fetch():
    # 招式2: 用第三方 Proxy 轉 IP, 避開 Akamai 封 GitHub IP
    live = {}
    target = 'https://www.manulife.com.hk/zh-hk/individual/fund-price/mpf.html/v2/fundlist?product=%E5%AE%8F%E5%88%A9%E7%92%B0%E7%90%83%E7%B2%BE%E9%81%B8%28%E5%BC%B7%E7%A9%8D%E9%87%91%29%E8%A8%88%E5%8A%83&productId=8'
    proxies = [
        'https://api.allorigins.win/raw?url=' + urllib.parse.quote(target, safe=''),
        'https://corsproxy.io/?url=' + urllib.parse.quote(target, safe=''),
        'https://api.codetabs.com/v1/proxy?quest=' + urllib.parse.quote(target, safe=''),
    ]
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36', 'Accept-Language': 'zh-HK,zh;q=0.9,en;q=0.8'}
    for purl in proxies:
        try:
            DEBUG_LOGS.append('proxy try ' + purl[:60])
            r = requests.get(purl, headers=headers, timeout=40)
            txt = r.text
            DEBUG_LOGS.append('proxy len ' + str(len(txt)) + ' has SHK: ' + str('SHK' in txt) + ' has AccessDenied: ' + str('Access Denied' in txt))
            if 'SHK' in txt and 'Access Denied' not in txt:
                parsed = parse_inner_text(txt)
                DEBUG_LOGS.append('proxy parsed ' + str(len(parsed)))
                for kk, vv in parsed.items():
                    live[kk] = vv
                if len(live) >= 15:
                    API_HITS.append(purl[:80])
                    break
        except Exception as e:
            DEBUG_LOGS.append('proxy fail ' + str(e)[:200])
    return live

def try_playwright_stealth():
    # 招式1: 真 Chrome + Stealth + 人手行為, 唔用 headless Chromium (太易認)
    live = {}
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        DEBUG_LOGS.append('no playwright: ' + str(e)[:200])
        return live
    try:
        with sync_playwright() as p:
            # 試真 Chrome, 唔得先用 Chromium
            try:
                browser = p.chromium.launch(channel='chrome', headless=True, args=['--no-sandbox', '--disable-blink-features=AutomationControlled', '--disable-features=IsolateOrigins,site-per-process'])
                DEBUG_LOGS.append('launch real Chrome OK')
            except Exception as e:
                DEBUG_LOGS.append('real Chrome fail, fallback Chromium: ' + str(e)[:150])
                browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-blink-features=AutomationControlled'])
            context = browser.new_context(user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36', viewport={'width': 1400, 'height': 2400}, locale='zh-HK', timezone_id='Asia/Hong_Kong', extra_http_headers={'Accept-Language': 'zh-HK,zh;q=0.9,en;q=0.8', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8', 'Referer': 'https://www.google.com.hk/'})
            # 刪走 webdriver 特徵
            context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined}); window.chrome = {runtime: {}}; Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3]}); Object.defineProperty(navigator, 'languages', {get: () => ['zh-HK', 'zh', 'en']});")
            page = context.new_page()
            def on_response(resp):
                try:
                    url = resp.url
                    if any(k in url.lower() for k in ['fund', 'price', 'mpf', 'api']):
                        body = resp.text()
                        if 'SHK' in body and len(body) > 500 and 'Access Denied' not in body:
                            API_HITS.append(url[:120])
                            try:
                                j = json.loads(body)
                                # 遞歸搵。P0 修正：宏利 fundslist 嘅結構係
                                # {classId/fundId: 'SHK130' 或 'DIS148', nav: {price, changePercent, asOfDate: '2026-12-23'}, cumulativeReturns: {periods: [...]}}，
                                # 舊 code 只睇 o.get('nav') 當數字、同埋只認 SHK/DHK，
                                # 所以 DIS148/DIS149 永遠畀人掉咗，跌去 04/11 備援。
                                def rec(o):
                                    if isinstance(o, dict):
                                        raw_c = o.get('classId') or o.get('fundCode') or o.get('code') or o.get('id')
                                        c = normalise_code(raw_c) if raw_c else None
                                        if c and (c.startswith('SHK') or c.startswith('DHK')):
                                            nav = o.get('nav')
                                            pr = None
                                            chg = 0.0
                                            dte = 'auto'
                                            if isinstance(nav, dict):
                                                try:
                                                    pr = float(nav.get('price'))
                                                except Exception:
                                                    pr = None
                                                try:
                                                    chg = float(nav.get('changePercent') or 0)
                                                except Exception:
                                                    chg = 0.0
                                                dte = _fmt_api_date(nav.get('asOfDate')) if nav.get('asOfDate') else str(o.get('date') or o.get('asOf') or 'auto')
                                            else:
                                                pr = o.get('price') or o.get('unitPrice')
                                                if pr is not None:
                                                    pr = float(pr)
                                                    chg = float(o.get('change') or 0)
                                            # DHK121 利息基金 NAV 係 0，唔係價，唔好存
                                            if pr is not None and pr > 0:
                                                entry = {'price': pr, 'chg': chg, 'date': dte, 'source': 'manulife_auto_api'}
                                                entry.update(_cumulative_map(o.get('cumulativeReturns')))
                                                live[c] = entry
                                        for vv in o.values():
                                            rec(vv)
                                    elif isinstance(o, list):
                                        for vv in o:
                                            rec(vv)
                                rec(j)
                            except:
                                pass
                except:
                    pass
            page.on('response', on_response)
            urls = ['https://www.manulife.com.hk/zh-hk/individual/fund-price/mpf.html/v2/fundlist?product=%E5%AE%8F%E5%88%A9%E7%92%B0%E7%90%83%E7%B2%BE%E9%81%B8%28%E5%BC%B7%E7%A9%8D%E9%87%91%29%E8%A8%88%E5%8A%83&productId=8', 'https://www.manulife.com.hk/en/individual/funds/mpf-fund-prices.html']
            for url in urls:
                try:
                    DEBUG_LOGS.append('goto stealth ' + url)
                    page.goto('https://www.google.com.hk', wait_until='domcontentloaded', timeout=30000)
                    page.wait_for_timeout(2000)
                    page.goto(url, wait_until='domcontentloaded', timeout=90000)
                    page.wait_for_timeout(8000)
                    # 人手碌頁 + 滑鼠移動, 扮真人
                    for y in [400, 1000, 1800, 2800, 4000]:
                        page.mouse.move(600, 400)
                        page.evaluate('window.scrollTo(0,' + str(y) + ')')
                        page.wait_for_timeout(1200)
                    page.wait_for_timeout(4000)
                    inner = page.evaluate('() => document.body.innerText')
                    DEBUG_LOGS.append('stealth inner len ' + str(len(inner)) + ' head: ' + inner[:400].replace(chr(10), ' | '))
                    if 'Access Denied' in inner or 'errors.edgesuite' in inner:
                        DEBUG_LOGS.append('仍畀 Akamai 封, 試下一招 Proxy')
                        continue
                    parsed = parse_inner_text(inner)
                    DEBUG_LOGS.append('stealth parsed ' + str(len(parsed)) + ' dates: ' + ','.join(sorted(set([v['date'] for v in parsed.values()]))))
                    for kk, vv in parsed.items():
                        live[kk] = vv
                    if len(live) >= 15:
                        break
                except Exception as e:
                    DEBUG_LOGS.append('stealth url fail ' + str(e)[:300])
            browser.close()
    except Exception as e:
        DEBUG_LOGS.append('stealth fatal ' + str(e)[:400])
    return live

def build_final():
    # P0 順序：直接 API（快，預期 Akamai 403，唔得唔緊要）-> Playwright Stealth（主來源，喺瀏覽器入面截 API，DIS 已經修好）-> Proxy -> 11月備援
    # HKIFA 係獨立第二來源，全程都試，唔會因為宏利失敗而無埋佢。
    hkifa = try_hkifa_fetch()
    auto = try_api_fetch()
    if len(auto) < 15:
        DEBUG_LOGS.append('api direct 得 ' + str(len(auto)) + ' 隻, 轉 Stealth')
        stealth = try_playwright_stealth()
        for kk, vv in stealth.items():
            if kk not in auto:
                auto[kk] = vv
    if len(auto) < 15:
        DEBUG_LOGS.append('stealth 得 ' + str(len(auto)) + ' 隻, 轉 Proxy')
        proxy = try_proxy_fetch()
        for kk, vv in proxy.items():
            if kk not in auto:
                auto[kk] = vv
    is_auto = len(auto) >= 15
    # live 隻數以來源唔係 fallback 計，唔好用 len(auto) 扮晒
    live_codes = [c for c, a in auto.items() if not str(a.get('source', '')).startswith('fallback')]
    live_n = len(live_codes)
    fallback_codes = [c for c in FALLBACK if c not in auto]
    final = {}
    if is_auto:
        for code, base in FALLBACK.items():
            if code in auto:
                a = auto[code]
                entry = {'zh': base['zh'], 'cat': base['cat'], 'price': a['price'], 'chg': a['chg'], 'date': a['date'], 'source': a.get('source', 'manulife_auto'), 'vs': None}
                for k in ('ytd', 'y1', 'y3', 'y5', 'y10'):
                    if a.get(k) is not None:
                        entry[k] = a[k]
                final[code] = entry
            else:
                final[code] = {'zh': base['zh'], 'cat': base['cat'], 'price': base['price'], 'chg': base['chg'], 'date': base['date'], 'source': 'fallback', 'vs': None}
        latest = max([v['date'] for v in auto.values()], default='auto')
    else:
        for code, base in FALLBACK.items():
            final[code] = {'zh': base['zh'], 'cat': base['cat'], 'price': base['price'], 'chg': base['chg'], 'date': base['date'], 'source': 'fallback_0511', 'vs': None}
        latest = '05/11/2026 (5隻) + 04/11/2026 (24隻)'
        live_n = 0
        fallback_codes = list(FALLBACK.keys())
    DEBUG_LOGS.append('build_final live ' + str(live_n) + '/29 fallback ' + ','.join(fallback_codes) + ' DIS148=' + str(final.get('SHK148', {}).get('source')) + ' DIS149=' + str(final.get('SHK149', {}).get('source')))
    return final, is_auto, latest, auto, hkifa, live_n, fallback_codes

def ai_score(code, info):
    # P0: 刪晒所有寫死基金名、寫死日期、寫死升跌嘅分數。
    # 分數只由當日實測升跌計，理由只寫當日日期 + 當日升跌，唔再有「05/11 +3.41%」呢類舊數。
    # 呢個唔係買賣建議，只係按升跌幅度分級，方便一眼睇邊隻郁得勁。
    chg = info.get('chg')
    date = str(info.get('date') or '')
    if chg is None:
        return (50, '無數據', date + ' 無當日升跌')
    if chg >= 2:
        return (80, '升幅較大', date + ' ' + fmt(chg) + '%')
    if chg >= 0.5:
        return (65, '上升', date + ' ' + fmt(chg) + '%')
    if chg <= -2:
        return (35, '跌幅較大', date + ' ' + fmt(chg) + '%')
    if chg <= -0.5:
        return (45, '下跌', date + ' ' + fmt(chg) + '%')
    return (55, '窄幅', date + ' ' + fmt(chg) + '%')

def build_msg(final, is_auto, latest, hkifa=None, live_n=0, fallback_codes=None):
    # P0: 數據誠實頭 + 動態建議。唔再有寫死嘅 05/11 建議，唔再有「9月至今」寫死 vs。
    hkifa = hkifa or {}
    fallback_codes = fallback_codes or []
    today = dt.now().strftime('%d/%m/%Y %H:%M')
    yest = (dt.now() - timedelta(days=1)).strftime('%d/%m/%Y')
    # 數據夠唔夠出建議：即時 >=20 隻，而且 DIS 兩隻都唔係備援，先至出 AI 分級
    dis_live = str(final.get('SHK148', {}).get('source', '')).startswith('manulife') and str(final.get('SHK149', {}).get('source', '')).startswith('manulife')
    data_ok = bool(is_auto) and live_n >= 20 and dis_live
    msg = ''
    if is_auto:
        msg += '📊 宏利全29基金 AI日報 - ' + today + ' [' + VERSION + ' ✅]\n'
    else:
        msg += '📊 宏利全29基金 AI日報 - ' + today + ' [' + VERSION + ' 備援價]\n'
    msg += '今天 ' + dt.now().strftime('%d/%m/%Y') + ' | 截至 ' + str(latest) + ' | 目標昨日 ' + yest + ' | 29隻\n'
    msg += '數據：即時 ' + str(live_n) + '/29 隻 | 備援 ' + str(len(fallback_codes)) + ' 隻\n'
    if fallback_codes:
        msg += '備援（舊價，唔係今日價）：' + ', '.join(fallback_codes) + '\n'
    if not data_ok:
        msg += '⚠️ 即時數據不足，今日只報價，唔出操作建議。\n'
    msg += '來源 ' + ('manulife_auto' if is_auto else 'fallback_0511') + ' | API命中: ' + str(len(API_HITS)) + '\n'
    # DIS 獨立一行，寫明來源，唔好再扮係普通一隻
    d148 = final.get('SHK148', {})
    d149 = final.get('SHK149', {})
    if d148.get('price') is not None:
        msg += 'DIS：SHK148 核心 $' + '{:.3f}'.format(d148['price']) + ' ' + fmt(d148.get('chg')) + '% as of ' + str(d148.get('date')) + ' (' + str(d148.get('source')) + ')\n'
    if d149.get('price') is not None:
        msg += 'DIS：SHK149 65歲後 $' + '{:.3f}'.format(d149['price']) + ' ' + fmt(d149.get('chg')) + '% as of ' + str(d149.get('date')) + ' (' + str(d149.get('source')) + ')\n'
    if hkifa:
        msg += 'HKIFA 參考組合（非宏利 NAV，FTSE Russell）：Core 指數 ' + '{:.2f}'.format(hkifa['core']['index']) + ' 單日 ' + fmt(hkifa['core']['daily']) + '% 12月至今 ' + fmt(hkifa['core']['mtd']) + '%；Age65 指數 ' + '{:.2f}'.format(hkifa['age65']['index']) + ' 單日 ' + fmt(hkifa['age65']['daily']) + '% 12月至今 ' + fmt(hkifa['age65']['mtd']) + '%（截至 ' + str(hkifa.get('date')) + '）\n'
    msg += '━━━━━━━━━━━━━━━━━━━━\n\n'
    vals = []
    for c, v in final.items():
        if v.get('chg') is not None:
            vals.append((c, v))
    vals.sort(key=lambda x: x[1]['chg'], reverse=True)
    gain_parts = []
    for c, v in vals[:3]:
        gain_parts.append(c + ' ' + fmt(v['chg']) + '%')
    lose_parts = []
    for c, v in vals[-3:]:
        lose_parts.append(c + ' ' + fmt(v['chg']) + '%')
    msg += '🔥 升幅 ' + ', '.join(gain_parts) + '\n'
    msg += '❄️ 跌幅 ' + ', '.join(lose_parts) + '\n'
    big = [(c, v) for c, v in vals if abs(v['chg']) >= 2]
    if big:
        msg += '🚨 單日升跌超過 2%：' + ', '.join([c + ' ' + fmt(v['chg']) + '%' for c, v in big]) + '\n'
    else:
        msg += '今日無基金單日升跌超過 2%\n'
    msg += '\n'
    cats = [
        ('股票9隻', ['SHK126','SHK127','SHK128','SHK129','SHK130','SHK131','SHK136','SHK137','SHK145']),
        ('債券4隻', ['SHK132','SHK133','SHK146','SHK147']),
        ('保證3隻', ['DHK121','SHK122','SHK125']),
        ('混合6隻', ['SHK123','SHK124','SHK134','SHK135','SHK138','SHK150']),
        ('DIS2隻', ['SHK148','SHK149']),
        ('目標5隻', ['SHK140','SHK141','SHK142','SHK143','SHK144']),
    ]
    for cat_name, codes in cats:
        msg += '\n【' + cat_name + '】\n'
        for code in codes:
            v = final[code]
            if v['price'] is None:
                msg += 'DHK121 利息基金 - 每月利率 0.875%\n'
                continue
            chg = v['chg']
            if abs(chg) >= 2:
                flag = '🚨'
            elif chg >= 0.5:
                flag = '🟢'
            elif chg <= -0.5:
                flag = '🔴'
            else:
                flag = ''
            price_s = '{:.3f}'.format(v['price'])
            line = flag + code + ' ' + v['zh'] + ' $' + price_s + ' ' + fmt(chg) + '% as of ' + str(v['date'])
            # YTD 只有 API 真係返咗先顯示，唔再用寫死嘅「9月至今」
            if v.get('ytd') is not None:
                line += ' (YTD ' + fmt(v['ytd']) + '%)'
            if str(v.get('source', '')).startswith('fallback'):
                line += ' [備援舊價]'
            msg += line + '\n'
    if data_ok:
        msg += '\n━━━━━━━━━━━━ 當日升跌分級（只供參考，非買賣建議）\n'
        scored = []
        for code, info in final.items():
            if code == 'DHK121':
                continue
            s, a, r = ai_score(code, info)
            scored.append((code, s, a, r, info))
        scored.sort(key=lambda x: x[1], reverse=True)
        for code, s, a, r, info in scored[:10]:
            price_s = '{:.3f}'.format(info['price'])
            msg += a + ' ' + code + ' ' + str(s) + '分 $' + price_s + ' ' + fmt(info['chg']) + '% | ' + r + '\n'
        # 今日焦點全部由實測數據計，唔再寫死任何基金、日期、價錢
        top_g = vals[0] if vals else None
        top_l = vals[-1] if vals else None
        msg += '\n━━━━━━━━━━━━ 今日焦點（由實測數據計）\n'
        if top_g:
            msg += '升幅最大：' + top_g[0] + ' ' + top_g[1]['zh'] + ' ' + fmt(top_g[1]['chg']) + '% as of ' + str(top_g[1]['date']) + '\n'
        if top_l:
            msg += '跌幅最大：' + top_l[0] + ' ' + top_l[1]['zh'] + ' ' + fmt(top_l[1]['chg']) + '% as of ' + str(top_l[1]['date']) + '\n'
        msg += 'MPF 係長線，單日升跌唔等於要即刻轉倉；按你 2027 計劃，偏離超過 5% 先再諗再平衡。\n'
    else:
        msg += '\n⚠️ 未出 AI 分級，因為即時數據未夠齊（要 >=20 隻即時，而且 DIS 兩隻都要即時）。\n'
    if not is_auto:
        msg += '\n⚠️ 自動 Debug: ' + ' | '.join(DEBUG_LOGS[:4]) + '\n'
        msg += 'API命中: ' + ', '.join(API_HITS[:2]) + '\n'
    msg += '\n🔗 https://ac7127.github.io/manulife-mpf-tracker/\n'
    msg += '✅ ' + VERSION + ' 刪寫死建議 + DIS 雙來源 + Telegram 送出記錄'
    return msg

def _hkt_now():
    return dt.now(timezone.utc).astimezone(timezone(timedelta(hours=8))).strftime('%d/%m/%Y %H:%M:%S')

def _mask_chat_id(cid):
    # prices.json 係公開檔（GitHub Pages 會讀到），所以 Chat ID 只留尾 4 位，Token 絕對唔寫入去。
    s = str(cid or '')
    return ('***' + s[-4:]) if len(s) >= 4 else '***'

def _check_token():
    # V17.1：先打 getMe 驗證 Token 有無效，唔好直接去 sendMessage 先至知 401。
    # getMe 返 401 = Token 已 revoke / 錯；返 200 會帶埋 bot username，方便對返係邊個 Bot。
    if not BOT_TOKEN:
        return {'ok': False, 'status': None, 'error': 'missing_token', 'bot_username': None}
    try:
        r = requests.get('https://api.telegram.org/bot' + BOT_TOKEN + '/getMe', timeout=15)
        try:
            j = r.json()
        except Exception:
            j = {}
        if r.status_code == 200 and j.get('ok'):
            return {'ok': True, 'status': 200, 'error': None, 'bot_username': (j.get('result') or {}).get('username')}
        err = (j.get('description') or 'getMe failed') if isinstance(j, dict) else 'getMe failed'
        return {'ok': False, 'status': r.status_code, 'error': err, 'bot_username': None}
    except Exception as e:
        return {'ok': False, 'status': None, 'error': 'connection: ' + str(e)[:200], 'bot_username': None}

def send_safe(text):
    # V17.1：重寫。舊版只 print 一個 status code 去 workflow log，log 無存檔，
    # prices.json 又無 Telegram 記錄，所以送失敗都無人知，repo 照 commit 當成功。
    # 新版：每段最多試 3 次；429 跟 Telegram 嘅 Retry-After（最多等 60 秒）；
    # 401（Token 錯 / 已 revoke）同 403（Bot 被 block / Chat ID 錯）係永久錯，即停唔重試；
    # 每次結果（狀態碼、錯誤、message_id、時間）全部寫入 prices.json 嘅 telegram 欄，
    # 下次跑完一睇就知係成功、Token 錯、定係連唔到 api.telegram.org。
    delivery = {
        'version': VERSION,
        'started_at_hkt': _hkt_now(),
        'secrets_present': bool(BOT_TOKEN) and bool(CHAT_ID),
        'chat_id_masked': _mask_chat_id(CHAT_ID) if CHAT_ID else None,
        'getme': None,
        'chunks_total': 0,
        'chunks_sent': 0,
        'total_chars': len(text),
        'attempts': [],
        'status': 'not_started',
        'last_error': None,
    }
    if not BOT_TOKEN or not CHAT_ID:
        delivery['status'] = 'skipped_no_secrets'
        delivery['last_error'] = 'missing BOT_TOKEN or CHAT_ID secret'
        delivery['finished_at_hkt'] = _hkt_now()
        print(text)
        print('TELEGRAM_DELIVERY status=skipped_no_secrets error=missing BOT_TOKEN or CHAT_ID secret')
        return delivery
    delivery['getme'] = _check_token()
    if not delivery['getme']['ok']:
        delivery['status'] = 'token_invalid' if delivery['getme'].get('status') == 401 else 'failed'
        delivery['last_error'] = 'getMe ' + str(delivery['getme'].get('status')) + ': ' + str(delivery['getme'].get('error'))
        delivery['finished_at_hkt'] = _hkt_now()
        print('TELEGRAM_DELIVERY status=' + delivery['status'] + ' error=' + str(delivery['last_error']))
        return delivery
    url = 'https://api.telegram.org/bot' + BOT_TOKEN + '/sendMessage'
    # 切段：Telegram 每則上限 4096 字，留返 3800 做一段
    chunks = []
    t = text
    while len(t) > 0:
        if len(t) <= 3800:
            chunk = t
        else:
            chunk = t[:3800].rsplit('\n', 1)[0]
            if not chunk:
                chunk = t[:3800]
        chunks.append(chunk)
        t = t[len(chunk):]
    delivery['chunks_total'] = len(chunks)
    permanent_fail = False
    for i, chunk in enumerate(chunks, start=1):
        sent = False
        for attempt in range(1, 4):
            rec = {'chunk': i, 'attempt': attempt, 'status': None, 'ok': False, 'error_code': None, 'error': None, 'message_id': None}
            try:
                r = requests.post(url, json={'chat_id': CHAT_ID, 'text': chunk}, timeout=25)
                rec['status'] = r.status_code
                try:
                    j = r.json()
                except Exception:
                    j = {}
                if r.status_code == 200 and j.get('ok'):
                    rec['ok'] = True
                    rec['message_id'] = (j.get('result') or {}).get('message_id')
                    sent = True
                else:
                    rec['error_code'] = j.get('error_code') if isinstance(j, dict) else None
                    rec['error'] = (j.get('description') or r.text[:200]) if isinstance(j, dict) else r.text[:200]
                    if r.status_code in (401, 403):
                        permanent_fail = True
                delivery['attempts'].append(rec)
                print('Telegram chunk ' + str(i) + ' attempt ' + str(attempt) + ' ' + str(r.status_code) + ' ' + str(rec.get('error') or 'ok'))
            except Exception as e:
                rec['status'] = None
                rec['error'] = 'connection: ' + str(e)[:200]
                delivery['attempts'].append(rec)
                print('Telegram chunk ' + str(i) + ' attempt ' + str(attempt) + ' connection fail ' + str(e)[:200])
            if sent:
                break
            if permanent_fail:
                break
            if attempt < 3:
                # 429：跟 Telegram 指示嘅 Retry-After；其他就等 5 秒、10 秒再試
                wait = 5 * attempt
                try:
                    ra = int(r.headers.get('Retry-After', 0)) if 'r' in locals() and r is not None else 0
                    if ra:
                        wait = min(ra, 60)
                except Exception:
                    pass
                time.sleep(wait)
        if sent:
            delivery['chunks_sent'] += 1
        else:
            delivery['last_error'] = 'chunk ' + str(i) + ': ' + str(delivery['attempts'][-1].get('error'))
            break
        time.sleep(1.2)
    if delivery['chunks_sent'] == delivery['chunks_total'] and delivery['chunks_total'] > 0:
        delivery['status'] = 'sent'
    elif delivery['chunks_sent'] > 0:
        delivery['status'] = 'partial'
    else:
        delivery['status'] = 'failed'
    delivery['finished_at_hkt'] = _hkt_now()
    print('TELEGRAM_DELIVERY status=' + delivery['status'] + ' chunks=' + str(delivery['chunks_sent']) + '/' + str(delivery['chunks_total']) + ' error=' + str(delivery['last_error']))
    return delivery

if __name__ == '__main__':
    final, is_auto, latest, auto, hkifa, live_n, fallback_codes = build_final()
    m = build_msg(final, is_auto, latest, hkifa=hkifa, live_n=live_n, fallback_codes=fallback_codes)
    print(m)
    delivery = send_safe(m)
    DEBUG_LOGS.append('telegram ' + str(delivery.get('status')) + ' chunks ' + str(delivery.get('chunks_sent')) + '/' + str(delivery.get('chunks_total')) + ' getme ' + str((delivery.get('getme') or {}).get('status')) + ' ' + str(delivery.get('last_error') or ''))
    with open('prices.json', 'w', encoding='utf-8') as f:
        json.dump({'as_of': str(latest), 'is_auto': is_auto, 'version': VERSION, 'live_n': live_n, 'fallback_codes': fallback_codes, 'hkifa': hkifa, 'telegram': delivery, 'debug_logs': DEBUG_LOGS, 'api_hits': API_HITS, 'funds': final}, f, ensure_ascii=False, indent=2)
