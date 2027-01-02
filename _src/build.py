"""광진점 사이트 빌드
body.html(첫 페이지) + posts_src/*.html(스타랩 이야기 글) -> dist/ (실제 사이트), preview/ (검토용 아티팩트)
도메인이 정해지면 DOMAIN만 바꿔 다시 실행한다. 예: DOMAIN = "https://starlabgj.kr"
사진은 저장소 맨 위 img/ 폴더에 둔다.
"""
import glob, html, json, os, re, shutil
from datetime import date

DOMAIN = "https://starlabcoding.co.kr"
OUT, PREV = "..", "preview"  # 사이트는 저장소 맨 위에 만든다. _src 안에서 실행

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500'
         '&family=IBM+Plex+Sans+KR:wght@400;500;700&display=swap">')

# 구글 애널리틱스 (속성: 스타랩코딩학원 광진점 홈페이지, 스트림: 광진점 홈페이지)
# 실제 도메인에서만 켜진다. 미리보기·로컬에서는 기록하지 않음
GA_ID = "G-SXYG0R5WMM"
# 챗GPT 광고(OpenAI 광고 관리자) 전환 픽셀 — 데이터 소스 '광진점 홈페이지', 전환 이벤트 '샘플클래스 신청'(lead_created)
OAI_PIXEL = "XTH4KDB7iP9x85fC9mKH67"
# 샘플클래스 신청을 받는 구글 Apps Script 웹앱 주소 (신청 → 구글 시트 + 메일)
FORM_ENDPOINT = "https://script.google.com/macros/s/AKfycby6k2TKL4GjP-XzRct7w_7yKdNAslZeJEhDgeK1nBIh6rZuuf9nP146p9yayOhi58ch_g/exec"
# 원장·학원 기기 제외: 주소 끝에 ?internal 을 붙여 한 번 열면 그 브라우저는 이후 기록 안 함 (?internal=off 로 해제)
# 자동화 브라우저(navigator.webdriver)도 기록하지 않음
ANALYTICS = """<script>
window.slTrack = /(^|\\.)starlabcoding\\.co\\.kr$/.test(location.hostname) && !navigator.webdriver;
try {
  if (/[?&]internal=off/.test(location.search)) localStorage.removeItem('sl_internal');
  else if (/[?&]internal\\b/.test(location.search)) localStorage.setItem('sl_internal', '1');
  if (localStorage.getItem('sl_internal') === '1') window.slTrack = false;
} catch (e) {}
if (window.slTrack) {
  var s = document.createElement('script'); s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=@@GA@@';
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', '@@GA@@');
  // 버튼 클릭 기록: 전화, 샘플클래스 신청, 카카오톡, 지도
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    var name = h.indexOf('tel:') === 0 ? 'phone_click'
      : /sub01-03-04|sample\\.html|#sample$/.test(h) ? 'sample_class_click'
      : h.indexOf('pf.kakao.com') > -1 ? 'kakao_click'
      : /map\\.kakao|map\\.naver/.test(h) ? 'map_click' : '';
    if (name) gtag('event', name, { link_url: h, transport_type: 'beacon' });
  });
}
// 챗GPT 광고 전환 (OpenAI 픽셀 @@OAI@@, 2026-10-23 원장 동의). 픽셀의 '자동 고급 매칭'은 끌 수 없어서,
// 신청서의 보호자 연락처가 넘어가지 않도록 신청이 끝나고 신청서를 비운 뒤에만 픽셀을 불러 'lead_created'를 보낸다
window.oaiLead = function () {
  if (!window.slTrack) return;
  !function(w,d,s,u){if(w.oaiq)return;var q=function(){q.q.push(arguments)};q.q=[];w.oaiq=q;var j=d.createElement(s);j.async=1;j.src=u;var f=d.getElementsByTagName(s)[0];f.parentNode.insertBefore(j,f)}(window,document,"script","https://bzrcdn.openai.com/sdk/oaiq.min.js");
  oaiq("init", { pixelId: "@@OAI@@" });
  oaiq("measure", "lead_created", { type: "customer_action" });
};
</script>""".replace("@@GA@@", GA_ID).replace("@@OAI@@", OAI_PIXEL)
# 네이버 광고 전환 추적 (프리미엄 로그 분석 공통 스크립트 + 신청 완료 'lead')
# 키(네이버공통키 na_account_id)는 검색광고시스템 [도구 > 프리미엄 로그 분석]에서 확인. 비어 있으면 아무것도 넣지 않는다
# 안내: https://naver.github.io/conversion-tracking/pages/01_script_guide_wcstrans/
NAVER_WA = ""
if NAVER_WA:
    ANALYTICS += """
<script src="https://wcs.naver.net/wcslog.js"></script>
<script>
if (window.wcs && window.slTrack) {
  if (!window.wcs_add) window.wcs_add = {};
  wcs_add["wa"] = "@@WA@@";
  wcs.inflow("starlabcoding.co.kr");
  wcs_do();
  window.naverLead = function () { wcs.trans({ type: "lead" }); };
}
</script>""".replace("@@WA@@", NAVER_WA)

PHOTO_ALT = {
    1: "광진구 구의동 스타랩코딩학원 광진점 교실",
    2: "유치부 STEAM 수업 교구 VEX123과 레고 에듀케이션 얼리 심플머신",
    3: "레고 에듀케이션 스파이크로 만든 로봇코딩 작품",
    4: "파이썬·C언어·임베디드 수업",
    5: "학생이 로봇을 조립하고 코딩하는 수업 장면",
    6: "스타랩코딩학원 광진점 대회 수상 트로피와 상장",
    7: "광나루로 602 대한빌딩(아트박스 건물) 입구",
}

body = open("body.html", encoding="utf-8").read()
STYLE = re.search(r"<style>.*?</style>", body, re.S).group(0)
HEADER = re.search(r'<header class="top">.*?</header>', body, re.S).group(0)
FOOTER_RAW = re.search(r"<footer>.*?</footer>", body, re.S).group(0)
FOOTER = FOOTER_RAW.replace("@@A@@", "../")


def strip(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def ld(o):
    return '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=1) + "\n</script>"


def photos(s, prefix):
    """photos/N.jpg 가 있으면 사진 자리를 실제 사진으로 바꾼다"""
    def sub(m):
        n = int(m.group(1))
        for ext in ("jpg", "jpeg", "png", "webp"):
            if os.path.exists(f"photos/{n}.{ext}"):
                return (f'data-photo="{n}"{m.group(2)}><img src="{prefix}photos/{n}.{ext}" '
                        f'alt="{PHOTO_ALT[n]}" loading="lazy" decoding="async">')
        return m.group(0)
    return re.sub(r'data-photo="(\d)"([^>]*)><div class="ph-slot">.*?</div>', sub, s, flags=re.S)


def links(s, home, posts, assets=""):
    return s.replace("@@H@@", home).replace("@@P@@", posts).replace("@@A@@", assets)


# ── 글 읽기 ──
posts = []
for f in sorted(glob.glob("posts_src/*.html")):
    raw = open(f, encoding="utf-8").read()
    head, content = raw.split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    meta["content"] = content.strip()
    posts.append(meta)
posts.sort(key=lambda p: p["date"], reverse=True)


def cat(p, pre="", a="", b=""):
    """분류가 '스타랩 이야기'(섹션 이름과 같음)면 표시하지 않는다"""
    c = p["category"]
    return "" if c in ("스타랩 이야기", "학원 소식") else f"{pre}{a}{c}{b}"


def dot(d):
    return d.replace("-", ".")


def post_list(items, prefix):
    rows = []
    for p in items:
        rows.append(
            f'<li><a href="{prefix}{p["slug"]}.html"><span class="meta"><time datetime="{p["date"]}">{dot(p["date"])}</time>'
            f'{cat(p, "", "<span>", "</span>")}</span><b>{p["title"]}</b><span class="sum">{p["summary"]}</span></a></li>')
    return '<ul class="posts">\n      ' + "\n      ".join(rows) + "\n    </ul>"


def page(title, desc, canon_path, extra_head, inner, og_type="website"):
    canon = (f'<link rel="canonical" href="{DOMAIN}/{canon_path}">\n'
             f'<meta property="og:url" content="{DOMAIN}/{canon_path}">\n') if DOMAIN else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow, max-snippet:-1">
{canon}<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="스타랩코딩학원 광진점">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta name="format-detection" content="telephone=no">
<meta name="naver-site-verification" content="a8d50ad0e07dc6b774fd50e51b22d8a8fe8e33a2">
<meta name="msvalidate.01" content="BCBAB9DD613C64F5482AE3939C244BC9">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
{('<link rel="alternate" type="application/rss+xml" title="학원 소식" href="' + DOMAIN + '/rss.xml">') if DOMAIN else ""}
{('<meta property="og:image" content="' + DOMAIN + '/img/hero.jpg">') if DOMAIN else ""}
{FONTS}
{extra_head}
{ANALYTICS}
</head>
<body>
{inner}
</body>
</html>
"""


# ── 첫 페이지 ──
faq = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", body, re.S)
assert len(faq) >= 6, len(faq)

org = {
    "@context": "https://schema.org",
    "@type": ["LocalBusiness", "EducationalOrganization"],
    "name": "스타랩코딩학원 광진점",
    "alternateName": ["스타랩 광진점", "스타랩코딩학원 광진센터"],
    "description": ("서울 광진구 구의동 스타랩코딩학원입니다. 7세부터 고등학생까지 학년별 과정이 이어집니다. "
                    "유치부(7세)는 STEAM 수업으로 코딩을 처음 시작합니다. 한 번 수업은 60분이고, 직접 만들고 움직여 보며 순서와 규칙을 익힙니다. "
                    "초등 저학년(초1~2)은 스파이크 에센셜로 로봇을 만들어 코딩으로 움직이는 로봇코딩과, 엔트리로 배우는 컴퓨터 사이언스 과정이 있습니다. 코딩을 처음 하는 학생도 이 단계부터 시작할 수 있습니다. "
                    "초등 고학년(초3~6)은 스파이크 프라임으로 센서를 쓰는 로봇 제어를 배우고, 초5부터는 파이썬·AI 로보틱스에서 텍스트 코딩을 시작합니다. 처음 오는 고학년은 레벨테스트로 맞는 단계를 바로 정합니다. "
                    "초등 고학년부터는 로보컵 코리아 오픈, 로보텍스, WRO 코리아 오픈, FLL 같은 국제 로봇대회에 출전합니다. 2021년부터 2026년까지 6년 연속 세계대회에 진출했고, 로보컵 코리아 오픈 1위, 로보텍스 아시아 챔피언십 3위, FLL 퓨처 디자이너 종합 1위를 거뒀습니다. 정보올림피아드(KOI) 초등부에서는 2025년 금상을 받았습니다. "
                    "중등은 C언어·자료구조와 MCU 기반 하드웨어 제어(임베디드)를 배우고, 알고리즘을 더 깊이 하려는 학생은 파이썬 알고리즘 반을 함께 듣습니다. 고교학점제로 듣게 될 고등학교 정보 교과(정보, 인공지능 기초, 데이터 과학) 대비도 함께 합니다. "
                    "중등 대회반(Lv6부터 편성)에서는 국제 로봇대회와 함께 정보올림피아드(KOI), 임베디드 SW 경진대회, 한국코드페어 SW공모전, NYPC 같은 SW 대회를 준비합니다. 임베디드 SW 경진대회 우수상·특별상(2023)과 장려상·아이디어상(2024), 청소년 IT 경시대회 파이썬 부문 동상(2025), 한국코드페어 SW공모전 본선 진출(2025·2026), NYPC 본선 진출(2025) 실적이 있습니다. "
                    "고등은 학생부종합전형(수시)을 준비하는 학생을 위한 코딩·AI 탐구 프로젝트를 합니다. 생활기록부 세부능력 및 특기사항(세특)과 진로활동에 담을 탐구 주제를 정하고 결과물까지 만듭니다. Git·오픈소스와 공모전 출전도 함께 합니다. "
                    "처음 오는 학생은 90분 샘플클래스로 수업을 먼저 경험할 수 있습니다. "
                    "7년 연속 전국대회 수상, 세계대회 진출 10회."),
    "telephone": "+82-2-444-1854",
    "address": {"@type": "PostalAddress", "streetAddress": "광나루로 602 대한빌딩 2층 201호",
                "addressLocality": "광진구", "addressRegion": "서울특별시", "postalCode": "05034", "addressCountry": "KR"},
    "areaServed": ["광진구", "구의동", "광장동"],
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "13:00", "closes": "20:30"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "10:00", "closes": "17:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "13:00", "closes": "17:00"},
    ],
    "sameAs": ["https://blog.naver.com/starlab_gwangjin", "https://pf.kakao.com/_jixhQG", "https://place.map.kakao.com/1836797483", "https://map.naver.com/p/entry/place/1851033882", "https://www.google.com/maps?cid=6081976291724688152"],
    "parentOrganization": {"@type": "Organization", "name": "스타랩코딩학원", "url": "https://star-lab.co.kr"},
    "knowsAbout": ["로봇코딩", "피지컬 AI", "AI 로보틱스", "파이썬", "C언어", "아두이노", "MCU", "임베디드", "머신러닝", "정보올림피아드", "로봇대회", "COS", "COS Pro"],
}
if DOMAIN:
    org["url"] = DOMAIN + "/"
    org["logo"] = DOMAIN + "/img/logo.png"
    org["image"] = [DOMAIN + "/img/hero.jpg", DOMAIN + "/img/method.jpg"]
faqld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faq]}

home = body.replace("@@LATEST@@", post_list(posts[:3], "posts/"))
home = links(home, "", "posts/", "")

TITLE = "광진구 코딩학원 스타랩 | 구의동 유치~고등 로봇코딩·파이썬·C언어"
# 네이버 서치어드바이저 기준: 설명문은 80자 이내 (2026-10-03)
DESC = "광진구 구의동 스타랩코딩학원 광진점. 7년 연속 전국대회 수상, 세계대회 진출 10회. 유치부 로봇코딩부터 파이썬·C언어까지 600차시 과정."

# ── 글 페이지 ──
def article(p):
    others = [o for o in posts if o["slug"] != p["slug"]][:3]
    return f"""{links(HEADER, "../index.html", "", "../")}
<main id="top">
  <div class="wrap">
    <article class="article">
      <p class="crumb"><a href="index.html">학원 소식</a>{cat(p, " · ")}</p>
      <h1>{p["title"]}</h1>
      <p class="byline"><time datetime="{p["date"]}">{dot(p["date"])}</time> · 스타랩코딩학원 광진점</p>
      <div class="answer"><span>짧게 답하면</span><p>{p["answer"]}</p></div>
      <div class="prose">
{p["content"]}
      </div>
      <p class="source">사진과 함께 보는 원문: <a href="{p["source"]}">스타랩 광진 블로그</a></p>
      <div class="ask">
        <h2>어디서부터 시작할지 궁금하다면</h2>
        <p>학년과 코딩 경험을 알려 주시면 레벨테스트와 상담으로 시작 단계를 함께 정합니다. 전화문의 <span class="num">02-444-1854</span></p>
        <div class="cta"><a class="btn" href="../sample.html">샘플클래스 신청</a><a class="btn ghost" href="https://pf.kakao.com/_jixhQG/chat">카카오톡 상담</a></div>
      </div>
    </article>
    <section class="article" style="padding-top:0" aria-label="다른 글">
      <h2 style="font-size:1.2rem">다른 글</h2>
      {post_list(others, "")}
    </section>
  </div>
</main>
{FOOTER}"""


def article_ld(p):
    o = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
         "description": p["summary"], "datePublished": p["date"], "inLanguage": "ko",
         "author": {"@type": "Organization", "name": "스타랩코딩학원 광진점"},
         "publisher": {"@type": "Organization", "name": "스타랩코딩학원 광진점"},
         "dateModified": p.get("updated", p["date"]),
         "isBasedOn": p["source"], "articleSection": p["category"]}
    if DOMAIN:
        o["mainEntityOfPage"] = f"{DOMAIN}/posts/{p['slug']}.html"
        o["image"] = DOMAIN + "/img/hero.jpg"
        o["publisher"]["logo"] = {"@type": "ImageObject", "url": DOMAIN + "/img/logo.png"}
    return ld(o)


LIST_INNER = f"""{links(HEADER, "../index.html", "", "../")}
<main id="top">
  <div class="wrap">
    <div class="article" style="max-width:52rem">
      <h1>학원 소식</h1>
      <p style="color:var(--sub)">상담에서 자주 받는 질문과 수업 이야기를 정리합니다. 사진이 담긴 원문은 스타랩 광진 블로그에 있습니다.</p>
      {post_list(posts, "")}
    </div>
  </div>
</main>
{FOOTER}"""


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


shutil.rmtree(PREV, ignore_errors=True)
shutil.rmtree(f"{OUT}/posts", ignore_errors=True)  # 글 페이지만 새로 만든다 (OUT 전체를 지우면 저장소가 날아감)

# 실제 사이트
# 첫 페이지: 2026-10-03 원장 컨펌 시안 D (home.py). 검색·통계 태그는 이 파일의 page()와 같은 것을 쓴다
import home as homepage
homepage.set_posts(posts[:3])
def head_of(title, desc, canon_path, extra_head, og_type="website"):
    """page()가 만드는 검색·통계 머리말에서 예전 글꼴만 뺀 것. 새 디자인 문서(home.py shell)의 <head>에 넣는다"""
    full = page(title, desc, canon_path, extra_head, "", og_type)
    return re.search(r"<head>\n(.*)\n</head>", full, re.S).group(1).replace(FONTS + "\n", "")


HEAD = head_of(TITLE, DESC, "", ld(org) + "\n" + ld(faqld))
INDEX = homepage.page(HEAD, FORM_ENDPOINT)
write(f"{OUT}/index.html", INDEX)

# 학원 소식 글·목록 (2026-10-03부터 첫 페이지와 같은 디자인)
for p in posts:
    others = [o for o in posts if o["slug"] != p["slug"]][:3]
    write(f"{OUT}/posts/{p['slug']}.html",
          homepage.article_page(head_of(f"{p['title']} | 광진구 스타랩코딩학원", p["summary"], f"posts/{p['slug']}.html",
                                        article_ld(p), "article"), FORM_ENDPOINT, p, others))
write(f"{OUT}/posts/index.html", homepage.list_page(head_of("학원 소식 | 광진구 스타랩코딩학원",
      "광진구 구의동 스타랩코딩학원 광진점 학원 소식. 학부모가 자주 묻는 질문과 수업 이야기, 로봇대회·정보올림피아드·자격증 소식을 정리합니다.", "posts/", ""),
      FORM_ENDPOINT, posts))

# 과정별 쪽 여섯 장 (pages.py): 네이버는 # 뒤를 읽지 않으므로 과정·실적·오시는 길에 제 주소를 준다
import pages
assert set(homepage.NEXT) <= {p["slug"] for p in posts}, set(homepage.NEXT) - {p["slug"] for p in posts}
for path, title, desc, body, cur, crumb, qa in pages.PAGES:
    assert len(desc) <= 80, (path, len(desc))  # 네이버 서치어드바이저 기준
    write(f"{OUT}/{path}", pages.doc(head_of(title, desc, path, "\n".join(ld(o) for o in pages.head_ld(path, crumb, qa))), FORM_ENDPOINT, body, cur))

# 샘플클래스 구조화 데이터 (2026-11-18 원장 "해봐라"): 화면에 이미 보이는 기준(90분·60분, 참가비 30,000원)을 기계가 읽게 적는다.
# 이름·설명·가격은 ChatGPT 비즈니스 프로필에 올린 상품(item_id STARLAB-SAMPLE)과 같게 둔다. 한쪽을 고치면 다른 쪽도 고친다
sample_ld = {
    "@context": "https://schema.org",
    "@type": "Service",
    "name": "샘플클래스 (초등·중등 90분, 유치부 60분)",
    "description": "유치부·초등·중학생 로봇·코딩 수업입니다. 참가비는 정규과정에 등록하시면 수강료에서 전액 차감합니다. "
                   "신청을 남겨 주시면 확인 후 전화로 수업 시간을 안내해 드립니다.",
    "provider": {"@type": ["LocalBusiness", "EducationalOrganization"], "name": org["name"],
                 "telephone": org["telephone"], "address": org["address"]},
    "areaServed": org["areaServed"],
    "offers": {"@type": "Offer", "price": "30000", "priceCurrency": "KRW", "availability": "https://schema.org/InStock"},
}
if DOMAIN:
    sample_ld["url"] = DOMAIN + "/sample.html"
    sample_ld["image"] = DOMAIN + "/img/hero.jpg"
    sample_ld["provider"]["url"] = DOMAIN + "/"
    sample_ld["offers"]["url"] = DOMAIN + "/sample.html"

# 샘플클래스 신청 페이지: 첫 페이지 #sample 과 같은 신청서만 따로 연 문서
write(f"{OUT}/sample.html", homepage.sample_page(head_of("샘플클래스 신청 | 광진구 스타랩코딩학원",
      "스타랩코딩학원 광진점 샘플클래스 신청. 유치부·초등·중학생 로봇·코딩 수업(초등·중등 90분, 유치부 60분). 참가비 30,000원.",
      "sample.html", ld(sample_ld)), FORM_ENDPOINT))

# 초등 로봇 부트캠프 마감 안내 (2026-12-30 원장): 퍼진 신청 링크로 온 사람에게 보여 준다. 메뉴·사이트맵에 넣지 않는다(noindex)
bc_head = head_of("초등 로봇 부트캠프 마감 | 광진구 스타랩코딩학원", "스타랩코딩학원 광진점 초등 로봇 부트캠프는 마감되었습니다.", "bootcamp.html", "")
bc_head = re.sub(r'(<meta name="robots" content=")[^"]*', r'\1noindex', bc_head)
write(f"{OUT}/bootcamp.html", homepage.bootcamp_page(bc_head, FORM_ENDPOINT))

# 당근 광고 랜딩 (2026-12-10 원장 "픽스 진행"): 폰 한 장짜리 샘플클래스 신청 페이지. 메뉴·사이트맵에 넣지 않는다(noindex)
# 광고별 첫 화면은 주소 끝 ?ad=seven 또는 utm_content. 그림은 img/start/ (수업 실사·영상만, AI 그림 금지)
write(f"{OUT}/start.html", open("start.html", encoding="utf-8").read()
      .replace("__GA__", GA_ID).replace("__FORM_ENDPOINT__", FORM_ENDPOINT).replace("__SRC_JS__", homepage.SRC_JS.strip())
      .replace("__BIRTH_JS__", homepage.BIRTH_JS).replace("__YOUNG_MSG__", homepage.YOUNG_MSG)
      .replace("__DATE_JS__", homepage.DATE_JS).replace("__DATE_CSS__", homepage.DATE_CSS).replace("__DATE_FIELD__", homepage.DATE_FIELD).replace("__DONE_TEXT__", homepage.DONE_TEXT))

# 학원 등록카드 (2026-10-16): 학원 태블릿에서 학부모가 작성·서명 → 앱스크립트 '광진점 등록카드'(register_apps_script.gs)
# → 원장 드라이브 '스타랩 등록서류' 서명 PDF + 원장 전용 시트 + 원장 메일. 메뉴·사이트맵·통계에 넣지 않는다(noindex)
REG_ENDPOINT = "https://script.google.com/macros/s/AKfycbxdMHel_wWxqdaETRVZYy4LJYrUm2f0g0LrxdnKkQMIT4QigdJTDvz_BfHx1CddBbU5/exec"
write(f"{OUT}/register.html", open("register.html", encoding="utf-8").read().replace("__REG_ENDPOINT__", REG_ENDPOINT))

# 영어 소개 한 쪽 (2026-12-19): AWS Activate 같은 해외 심사용. 회사·하는 일·연락처만, 한글 화면과 따로 둔다
write(f"{OUT}/en.html", open("en.html", encoding="utf-8").read())

# 없는 주소로 들어왔을 때 (GitHub Pages가 404.html을 보여 준다. 어느 깊이에서든 열리므로 링크는 절대 경로)
nf_head = head_of("페이지를 찾을 수 없습니다 | 스타랩코딩학원 광진점", "스타랩코딩학원 광진점", "", "")
nf_head = re.sub(r'<link rel="canonical"[^>]*>\n', "", nf_head)
nf_head = re.sub(r'<meta property="og:url"[^>]*>\n', "", nf_head).replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
write(f"{OUT}/404.html", homepage.notfound_page(nf_head, FORM_ENDPOINT))

bots = ["Googlebot", "Google-Extended", "Yeti", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
        "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Bingbot", "Daumoa"]
robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + "User-agent: *\nAllow: /\n"
if DOMAIN:
    robots += f"\nSitemap: {DOMAIN}/sitemap.xml\n"
    urls = [("", date.today().isoformat()), ("sample.html", date.today().isoformat()), ("en.html", date.today().isoformat()), ("posts/", posts[0]["date"])] + [(p[0], date.today().isoformat()) for p in pages.PAGES] + [(f"posts/{p['slug']}.html", p.get("updated", p["date"])) for p in posts]
    write(f"{OUT}/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{m}</lastmod></url>\n" for u, m in urls) + "</urlset>\n")
write(f"{OUT}/robots.txt", robots)

# RSS: 네이버 서치어드바이저 등에 새 글을 알리는 용도
if DOMAIN:
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    KST = timezone(timedelta(hours=9))
    def rfc(d):
        return format_datetime(datetime.fromisoformat(d).replace(hour=9, tzinfo=KST))
    items = "".join(
        f"  <item>\n    <title>{html.escape(p['title'])}</title>\n    <link>{DOMAIN}/posts/{p['slug']}.html</link>\n"
        f"    <guid isPermaLink=\"true\">{DOMAIN}/posts/{p['slug']}.html</guid>\n"
        f"    <description>{html.escape(p['summary'])}</description>\n    <category>{html.escape(p['category'])}</category>\n"
        f"    <pubDate>{rfc(p['date'])}</pubDate>\n  </item>\n" for p in posts)
    write(f"{OUT}/rss.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n<channel>\n'
          f"  <title>학원 소식 | 스타랩코딩학원 광진점</title>\n  <link>{DOMAIN}/posts/</link>\n"
          "  <description>광진구 구의동 스타랩코딩학원 광진점의 코딩 교육 이야기와 학부모 질문 정리</description>\n"
          f"  <language>ko</language>\n  <lastBuildDate>{rfc(posts[0]['date'])}</lastBuildDate>\n" + items + "</channel>\n</rss>\n")
write(f"{OUT}/CNAME", "starlabcoding.co.kr\n")  # 깃허브 페이지 도메인 연결용

# 검토용 아티팩트: 첫 페이지는 뼈대 없이, 글 페이지는 완전한 문서로
write(f"{PREV}/index.html", INDEX)
for p in posts:
    write(f"{PREV}/posts/{p['slug']}.html", open(f"{OUT}/posts/{p['slug']}.html", encoding="utf-8").read())
write(f"{PREV}/posts/index.html", open(f"{OUT}/posts/index.html", encoding="utf-8").read())
write(f"{PREV}/sample.html", open(f"{OUT}/sample.html", encoding="utf-8").read())
shutil.copy(f"{PREV}/index.html", "preview.html")  # Claude 미리보기용, 저장소에 올리지 않음  # 아티팩트 주소를 유지하려고 같은 파일 경로로 게시
print("ok:", len(posts), "posts,", len(faq), "faq")
