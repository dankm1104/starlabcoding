"""과정별 쪽 여섯 장: robot-coding · python · c-embedded · cos · awards · visit (2027-01-02 원장 "여섯 장 시안 만들기", 같은 날 "실행해"로 반영)

첫 화면 커리큘럼·대회·오시는 길은 주소가 # 뒤에 있어 네이버가 따로 읽지 못한다. 그래서 과정마다 제 주소를 둔다.
- 글은 학원 소식 글(posts_src)·학원 블로그·첫 페이지에 있는 사실만 쓴다. 첫 페이지 문단을 그대로 옮기지 않는다
- 실적은 home.py의 AWARDS·MORE에서 읽어 대회별로 다시 묶는다 (실적은 그쪽만 고치면 된다)
- 샘플클래스 단추는 위 메뉴, 제목 아래, 맨 아래 세 곳만
- N(...)은 지금 홈페이지·글·블로그에 없던 새 문장 표시. MARK=True(시안)일 때만 보이고 실제 사이트에는 글자만 나간다
"""
import html, re
import home as H

MARK = False
SITE = 'https://starlabcoding.co.kr'
def N(s): return f'<mark class="nw">{s}</mark>' if MARK else s

CSS = '''
.eye a{color:inherit}.eye a:hover{text-decoration:underline;text-underline-offset:3px}
.phero .sub{max-width:40rem}
.pg-h{font-size:36px;font-weight:500;line-height:1.15;letter-spacing:-.035em;margin:0 0 32px}
.pg-top{padding-top:0}
.pg-two{display:grid;grid-template-columns:5fr 7fr;gap:72px;align-items:start}
.pg-two.even{grid-template-columns:1fr 1fr;align-items:center}
.pg-img{margin:0;border-radius:24px;overflow:hidden;background:var(--sand)}
.pg-img img{width:100%;height:100%;object-fit:cover}
.pg-img.tall{aspect-ratio:4/5}
.pg-img.line{outline:1px solid rgba(28,28,30,.14);outline-offset:-1px}
.pg-cap{margin-top:12px;font-size:14px;color:var(--g5)}
.pg-rows{list-style:none;margin:0;padding:0;border-top:1px solid var(--ink)}
.pg-rows>li{display:grid;grid-template-columns:92px minmax(0,1fr);gap:20px;padding:20px 0;border-bottom:1px solid var(--line)}
.pg-rows .k{font-weight:600;color:var(--oi);font-variant-numeric:tabular-nums}
.pg-rows b{display:block;font-size:19px;font-weight:600;letter-spacing:-.025em;line-height:1.4}
.pg-rows p{margin-top:4px;color:rgba(28,28,30,.78)}
.pg-num>li{grid-template-columns:36px minmax(0,1fr)}
.pg-after{margin-top:20px;color:rgba(28,28,30,.78)}
.pg-works{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px}
.pg-works h3{font-size:20px;font-weight:600;letter-spacing:-.025em;padding-bottom:14px;border-bottom:1px solid var(--ink)}
.pg-works ul{list-style:none;margin:0;padding:0}
.pg-works a{display:block;padding:18px 0;border-bottom:1px solid var(--line)}
.pg-works a b{display:flex;justify-content:space-between;gap:12px;font-size:18px;font-weight:600;letter-spacing:-.02em}
.pg-works a i{font-style:normal;color:var(--oi);transition:transform .3s var(--easeOut)}
.pg-works a:hover b{color:var(--oi)}.pg-works a:hover i{transform:translateX(3px)}
.pg-works a span{display:block;margin-top:4px;color:var(--g5);font-size:15px}
.pg-codes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.pg-codes article{background:#fff;border-radius:24px;padding:32px;display:flex;flex-direction:column;gap:10px;min-width:0}
.pg-codes h3{font-size:20px;font-weight:600;letter-spacing:-.025em}
.pg-codes p{color:rgba(28,28,30,.78)}
.pg-codes pre{margin:10px 0 0;padding:20px 22px;border-radius:14px;background:#232326;color:#F3F1EE;font:14.5px/1.7 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:0;overflow-x:auto;word-break:normal;flex:1}
.pg-codes pre b{font-weight:400;color:#FFB45E}
.pg-q{font-size:20px;line-height:1.5;letter-spacing:-.02em;margin:-12px 0 32px}
.pg-tb{overflow-x:auto;border-top:1px solid var(--ink)}
.pg-tb table{width:100%;table-layout:fixed;border-collapse:collapse;line-height:1.55}
.pg-tb th,.pg-tb td{padding:18px 16px 18px 0;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;font-weight:400}
.pg-tb thead th{font-size:20px;font-weight:600;letter-spacing:-.025em}
.pg-tb thead td{width:22%}.pg-tb tbody th{color:var(--g5)}
.pg-big{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;list-style:none;margin:0;padding:0}
.pg-big li{background:#fff;border-radius:24px;padding:36px;display:flex;flex-direction:column;gap:6px}
.pg-big b{font-size:clamp(32px,4.4vw,56px);font-weight:600;letter-spacing:-.045em;line-height:1.1}
.pg-big a{color:var(--oi);margin-top:12px;font-weight:500}
.pg-comp{display:grid;grid-template-columns:200px minmax(0,5fr) minmax(0,6fr);gap:40px;padding:36px 0;border-bottom:1px solid var(--line);align-items:start}
.pg-comps{border-top:1px solid var(--ink)}
.pg-comps+.pg-h{margin-top:88px}
.pg-comp .lo{height:64px;display:flex;align-items:center}.pg-comp .lo img{max-width:160px;max-height:60px;object-fit:contain;object-position:left center}
.pg-comp h3{font-size:22px;font-weight:600;letter-spacing:-.03em;line-height:1.3}
.pg-comp .pg-ab{margin-top:8px;color:rgba(28,28,30,.78)}
.pg-comp .ln{display:flex;flex-direction:column;align-items:flex-start;gap:4px;margin-top:14px;font-size:15px}
.pg-ln,.pg-comp .ln a{color:var(--oi);text-decoration:underline;text-decoration-color:rgba(166,86,5,.35);text-underline-offset:4px}
.pg-ln:hover,.pg-comp .ln a:hover{text-decoration-color:currentColor}
.pg-res{list-style:none;margin:0;padding:0}
.pg-res li{display:grid;grid-template-columns:56px minmax(0,1fr);gap:12px;padding:10px 0;line-height:1.5}
.pg-res li+li{border-top:1px dashed var(--line)}.pg-res li:first-child{padding-top:2px}
.pg-res i{font-style:normal;color:var(--oi);font-weight:600;font-variant-numeric:tabular-nums}
.pg-res small{font-size:inherit;color:var(--g5)}.pg-res b{font-weight:600}
.pg-rows p .pg-ln{white-space:nowrap}
.pg-sand .pg-rows,.pg-sand .pg-works h3{border-color:var(--ink)}
.pg-sand .pg-rows>li{grid-template-columns:150px minmax(0,1fr)}
.faq .pg-ln{display:inline-block;margin:0 0 22px}.faq details p:has(+.pg-ln){padding-bottom:10px}
.pg-go{display:flex;gap:8px;flex-wrap:wrap;margin-top:24px}
.pg-hours{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 22px}.pg-hours dt{font-weight:500}.pg-hours dd{margin:0;font-variant-numeric:tabular-nums}
.next .nx{min-height:168px}
.nw{background:none;color:inherit}
@media (max-width:980px){
  .pg-h{font-size:28px;margin-bottom:22px}.pg-two,.pg-two.even{grid-template-columns:1fr;gap:28px}
  .pg-img.tall{aspect-ratio:4/3}.pg-img.tall.keep{aspect-ratio:4/5}.pg-works{grid-template-columns:1fr;gap:36px}.pg-codes{grid-template-columns:1fr}.pg-codes article{padding:24px 20px}
  .pg-comp{grid-template-columns:1fr;gap:16px;padding:28px 0}.pg-comp .lo{height:auto}.pg-comp .lo img{max-height:44px}
  .pg-comps+.pg-h{margin-top:64px}.pg-q{font-size:18px;margin:-6px 0 24px}
}
@media (max-width:700px){
  .pg-rows>li,.pg-sand .pg-rows>li{grid-template-columns:1fr;gap:4px;padding:18px 0}.pg-rows.pg-num>li{grid-template-columns:24px minmax(0,1fr)}.pg-two>.pg-h{margin-bottom:0}.pg-rows b{font-size:18px}
  .pg-big{grid-template-columns:1fr}.pg-big li{padding:26px 24px}
  .pg-tb thead th{font-size:17px}.pg-tb th,.pg-tb td{padding:14px 10px 14px 0;font-size:15px}.pg-tb thead td,.pg-tb tbody th{width:20%}.pg-tb thead th{width:40%}
  .pg-codes pre{font-size:11.5px;padding:14px}
  .pg-ln,.pg-comp .ln a{padding:8px 0}
}
'''

# ── 조각 ──
def post(slug): return f'posts/{slug}.html'
def more(text, slug): return f'<a class="pg-ln" href="{post(slug)}">{text}</a>'

def top(eye, eye_href, title, sub, b=None):
    e = f'<a href="{eye_href}">{eye}</a>' if eye_href else eye
    return (f'<section class="phero"><div class="cols">{H.phero(e, title, sub, H.btns(H.SAMPLE) if b is None else b)}</div></section>')

def rows(items):
    num = ' pg-num' if len(items[0][0]) == 1 else ''
    return f'<ul class="pg-rows{num}">' + ''.join(
        f'<li><span class="k">{k}</span><div><b>{t}</b>{f"<p>{d}</p>" if d else ""}</div></li>' for k, t, d in items) + '</ul>'

def faq(items):
    """묻는 말과 답. 답 밑에 자세한 글로 가는 링크를 둔다"""
    out = ''
    for q, a, ln in items:
        out += f'<details><summary>{q}</summary><p>{a}</p>{ln}</details>'
    return f'''<section id="faq"><div class="cols">
  {H.head('', '자주 묻는 질문')}
  <div class="faq">{out.replace('<details>', '<details open>', 1)}</div>
</div></section>'''

def nexts(items):
    cards = ''.join(f'<a class="nx appear" href="{h}"><span class="eye">{e}</span><b>{t}</b><span class="nx-b"><span></span><i aria-hidden="true">→</i></span></a>'
                    for e, t, h in items)
    return f'<section class="next"><div class="cols"><p class="lbl appear">이어서 보기</p><div class="nxs">{cards}</div></div></section>'

NX = {'robot': ('유치부~초6', '로봇코딩', 'robot-coding.html'), 'python': ('초5~', '파이썬 · AI 로보틱스', 'python.html'),
      'c': ('중2~', 'C언어 · 임베디드', 'c-embedded.html'), 'cos': ('초등·중등', 'COS · COS Pro 자격증', 'cos.html'),
      'awards': ('2020~2026', '대회별 실적', 'awards.html'), 'visit': ('구의동', '오시는 길', 'visit.html')}

# ── 1. 로봇코딩 ──
ROBOT_FAQ = [
    ('초등 3학년에 처음 시작해도 괜찮나요?',
     '괜찮습니다. 3학년부터는 수준별로 반을 나눕니다. 코딩이 처음인 학생은 기초부터 맞는 반에서 시작하고, 다른 곳에서 로봇코딩을 해 본 학생은 학년과 상관없이 실력에 맞는 반으로 들어갑니다.',
     more('초등 3학년 로봇코딩은 무엇이 달라지나요?', 'grade3-robot-coding')),
    ('학교 방과후 로봇을 했다면 어디서부터 시작하나요?',
     '방과후에서 어떤 교구로 어느 단계까지 했는지와 샘플클래스 결과를 보고 시작할 과정을 정합니다. 교구가 달라도 로봇을 만들어 본 경험은 그대로 도움이 됩니다.',
     more('방과후 로봇 다음 단계 자세히 보기', 'after-school-robot-next')),
    ('왜 레고 에듀케이션 교구를 쓰나요?',
     '가장 큰 장점은 대회입니다. FLL·로보텍스·WRO·로보컵 주니어처럼 한국 대회를 거쳐 세계대회까지 이어지는 큰 대회 가운데 레고 에듀케이션 교구를 주로 쓰는 대회가 많습니다. 학생은 수업 때 쓰던 익숙한 장비로 출전할 수 있습니다.',
     '<a class="pg-ln" href="awards.html">대회별 실적 보기</a>'),
    ('로봇코딩 다음에는 무엇을 배우나요?',
     '센서로 판단하는 로봇 제어를 익히고 초등 5학년부터 파이썬으로 올라갑니다.',
     '<a class="pg-ln" href="python.html">파이썬 과정 보기</a>'),
]
def robot():
    work = lambda items: '<ul>' + ''.join(f'<li><a href="{post(s)}"><b>{t}<i aria-hidden="true">→</i></b><span>{d}</span></a></li>' for t, d, s in items) + '</ul>'
    return f'''{top('커리큘럼', '#curriculum', '유치부부터 초등까지<br>로봇코딩', '모양을 멋지게 만드는 것보다<br>만든 로봇을 코드로 움직이는 데 시간을 더 씁니다.')}
<section class="pg-top"><div class="cols"><div class="pg-two">
  <figure class="pg-img tall appear"><img src="img/pages/robot-cart.jpg" width="860" height="1075" alt="학생이 만든 스파이크 로봇과 바퀴 달린 수레"></figure>
  <div class="appear"><h2 class="pg-h">{N('학년별로 배우는 것')}</h2>
  {rows([
      ('유치부', '얼리 심플머신 · 브릭큐 에센셜 · VEX123', '기어와 바퀴, 지렛대가 들어간 장치를 만듭니다. 화면 없이 버튼으로 로봇에게 길을 지시합니다.'),
      ('초등 1학년', '스파이크 에센셜 · 아이콘블록', '움직이는 구조물을 조립하고 태블릿에서 그림으로 된 블록으로 명령합니다.'),
      ('초등 2학년', '스파이크 에센셜 · 단어블록 · 엔트리', '조금 더 복잡한 미션을 받아 만들고 코딩합니다. 안 되면 고칩니다.'),
      ('초등 3학년~', '스파이크 프라임', '거리·색·힘 센서 값에 조건과 반복을 엮어 로봇이 스스로 판단하는 프로그램을 설계합니다.')])}
  <p class="pg-after">1~2학년은 한 번 수업에 작품 하나를 완성합니다. 3학년부터는 보통 두 번의 수업에 걸쳐 완성합니다.<br>2학년까지는 나이별로, 3학년부터는 수준별로 반을 나눕니다.</p></div>
</div></div></section>
<section class="sand"><div class="cols">
  <h2 class="pg-h">{N('수업에서 만드는 것')}</h2>
  <div class="pg-works appear">
    <div><h3>유치부</h3>{work([
        ('발사대 자동차', '얼마나 멀리 갈지 예측한 뒤 직접 재 봅니다', 'age7-relay'),
        ('움직이는 관절', '축과 도르래로 팔처럼 움직이는 관절을 만듭니다', 'age7-joint'),
        ('매달리는 원숭이', '손 모양을 비교하고 어디에 매달릴 수 있는지 실험합니다', 'age7-hand')])}</div>
    <div><h3>초등 저학년</h3>{work([
        ('케이블카', '모터가 몇 바퀴 돌면 도착할지 생각하며 움직입니다', 'cable-car'),
        ('택배 분류기', '컬러센서로 소포를 구분합니다', 'parcel-sorting'),
        ('드로잉 로봇', '바퀴 한 바퀴의 거리를 재서 사각형과 별을 그립니다', 'drawing-robot'),
        ('택시', '지도 위 경로를 따라 미술관까지 갑니다', 'taxi')])}</div>
    <div><h3>초등 3학년부터</h3>{work([
        ('나노봇', '컬러센서와 조건문으로 검은 선을 따라 달립니다', 'nanobot'),
        ('로봇 씨름', '샘플 없이 설계하고 작전을 짜서 원내 대회를 엽니다', 'robot-sumo-class'),
        ('공장 로봇팔', '하노이의 탑처럼 블록을 최소 횟수로 옮깁니다', 'robot-arm'),
        ('안전금고', '리스트로 비밀번호를 관리하는 3단계 보안 금고입니다', 'safe-box')])}</div>
  </div>
</div></section>
{faq(ROBOT_FAQ)}
{nexts([NX['python'], NX['cos']])}
{H.band()}'''

# ── 2. 파이썬 ──
PRIME_A = '''n = int(input())

for i in range(2, n + 1):
    prime = True
    for j in range(2, i):
        if i % j == 0:
            prime = False
    if prime:
        print(i)'''
PRIME_B = '''n = int(input())
left = [True] * (n + 1)

for i in range(2, n + 1):
    if left[i]:
        print(i)
        for j in range(i * 2, n + 1, i):
            left[j] = False'''
def code(s):
    s = html.escape(s)
    return '<pre><code>' + re.sub(r'\b(for|in|if|True|False)\b', r'<b>\1</b>', s) + '</code></pre>'

PY_FAQ = [
    ('블록코딩은 잘하는데 왜 파이썬에서 막히나요?',
     '대부분 실력 문제가 아니라 표현 방식이 바뀌어서 생기는 적응 과정입니다. 블록 대신 글자로 정확히 써야 하고, 작은 오타에도 실행이 멈추고, 빈 화면에서 순서를 스스로 정해야 하기 때문입니다.',
     more('블록코딩은 잘하는데 파이썬에서 막힌다면', 'python-after-block-coding')),
    ('파이썬을 시작해도 될지 어떻게 아나요?',
     '블록코딩을 몇 년 했는지보다, 자기가 만든 동작을 말로 설명하고 결과가 다르면 순서를 바꿔 다시 시도할 수 있는지를 봅니다. 파이썬 같은 텍스트 코딩은 초등 5~6학년 무렵이 적당합니다.',
     more('코딩은 몇 학년부터 시작하면 좋을까요?', 'coding-start-grade')),
    ('몇 달 배우면 다 배우나요?',
     '몇 달 만에 끝나는 과목이 아닙니다. 학생이 코딩을 배우는 목적은 기술 숙달보다 수학적·언어적 사고력을 훈련하는 데 있습니다. 이 훈련은 꾸준히 하는 것이 가장 중요합니다.',
     more('꾸준함이 중요한 까닭 자세히 보기', 'how-long-coding')),
    ('수학을 어려워해도 괜찮나요?',
     '코딩에 필요한 수학적 사고와 학교 수학 시험은 다른 영역입니다. 수학 성적이 중하위권인 학생이 코딩 프로젝트에서 뛰어난 논리력을 보이는 경우도 많습니다.',
     more('수학을 어려워하는 학생도 코딩을 잘할 수 있을까요?', 'coding-and-math')),
    ('AI가 코드도 짜 주는데 배워야 하나요?',
     'AI가 많은 일을 대신해 줄수록 문제를 정확히 정의하고, 판단 기준을 세우고, AI가 내놓은 오답을 가려내는 능력이 더 중요해집니다. 코딩은 이 능력을 가장 체계적으로 훈련하는 방법입니다.',
     more('AI가 코드도 짜 주는데, 왜 코딩을 배워야 하나요?', 'why-coding-with-ai')),
]
def python():
    return f'''{top('커리큘럼', '#curriculum', '초등 5학년부터<br>파이썬', '익숙한 반복과 조건을 짧은 파이썬 코드로 옮기고<br>화면이나 로봇의 움직임으로 확인하며 시작합니다.')}
<section class="pg-top"><div class="cols"><div class="pg-two even">
  <div class="appear"><figure class="pg-img line"><img src="{H.SHOT['python']}" width="1200" height="900" alt="{H.SHOT_ALT['python']}"></figure>
  <p class="pg-cap">{N('거리 센서로 장애물을 피하는 로봇 코드')}</p></div>
  <div class="appear"><h2 class="pg-h">파이썬 수업은 이렇게 이어집니다</h2>
  {rows([
      ('1', '기본 문법과 알고리즘', '이미 아는 블록이 파이썬에서 어떻게 바뀌는지 이어 줍니다.'),
      ('2', 'COS Pro 자격증', '파이썬으로 응시하는 1~3급 자격증입니다.'),
      ('3', '로봇 제어', 'MicroPython으로 로봇의 주행과 센서를 다룹니다.'),
      ('4', '머신러닝과 데이터 분석', '카메라로 인식한 결과를 로봇의 동작과 연결합니다.')])}</div>
</div></div></section>
<section class="sand"><div class="cols">
  <h2 class="pg-h">수업에서 다루는 예: 소수 찾기</h2>
  <p class="pg-q">“1부터 n까지의 자연수 중 소수만 출력하는 프로그램을 만드시오.”</p>
  <div class="pg-codes appear">
    <article><h3>{N('정의대로 하나씩 확인하기')}</h3><p>1과 자기 자신으로만 나누어떨어지는지 차례로 나눠 봅니다.</p>{code(PRIME_A)}</article>
    <article><h3>에라토스테네스의 체</h3><p>2를 남기고 2의 배수를 지우고, 3을 남기고 3의 배수를 지웁니다.</p>{code(PRIME_B)}</article>
  </div>
  <p class="pg-after">필요한 문법은 간단합니다. 어려운 건 소수를 어떻게 판별할지 정하는 일입니다.<br>방법이 하나가 아니라서 학생은 여러 해결 방법을 비교하고 고릅니다.</p>
</div></section>
<section style="padding-bottom:0"><div class="cols">
  <h2 class="pg-h">{N('정규수업 실력으로 받은 상')}</h2>
  <div class="pg-sand">{rows([
      ('2026 장려상', '청소년 로보틱스 챌린지 기초트랙', '본선 미션과 로봇이 모두 대회장에서 공개되는 대회입니다. 파이썬 로보틱스반 학생 두 명이 한 팀으로 나갔습니다. ' + more('대회 이야기', 'robotics-challenge-award-2026')),
      ('2025 동상·장려상', '청소년 IT 경시대회 파이썬 부문', '대회 준비를 따로 하지 않고 정규수업에서 배운 파이썬 기본기로 도전했습니다. ' + more('대회 이야기', 'it-contest-python'))])}</div>
</div></section>
{faq(PY_FAQ)}
{nexts([NX['c'], NX['cos']])}
{H.band()}'''

# ── 3. C언어 · 임베디드 ──
C_FAQ = [
    ('중학생이 왜 C언어를 배우나요?',
     'C언어는 컴퓨터공학, 정보과학, 로봇·임베디드 시스템의 기반이 되는 언어입니다. 중학생 때 익혀 두면 고등학교 심화 탐구와 세부능력특기사항 준비에서 주제에 더 깊게 접근할 수 있습니다.',
     more('중학생 코딩, 왜 C언어를 배우나요?', 'middle-school-c')),
    ('AI로 프로그램을 만드는 시대에도 필요한가요?',
     '만들기는 쉬워졌지만 잘 만들고 고치며 유지하기는 오히려 어려워졌습니다. 구조를 이해하는 힘이 잘 훈련된 학생은 AI의 도움을 받을 때 생산성이 크게 올라갑니다.',
     more('AI가 코드도 짜 주는데, 왜 코딩을 배워야 하나요?', 'why-coding-with-ai')),
    ('어디서부터 시작하나요?',
     'C언어는 처음 시작이 특히 중요합니다. 레벨테스트와 상담으로 학생에게 맞는 시작점을 정합니다.', ''),
    ('공모전은 언제 준비하나요?',
     '주요 공모전의 제출 마감이 9월 초에 몰려 있어 여름방학에 준비합니다. 주제는 학생이 정하고, 학원은 하드웨어 제작과 코딩, 보고서와 발표 준비를 돕습니다.',
     more('과학·SW 공모전은 왜 여름방학에 준비하나요?', 'contests-summer')),
]
def cembedded():
    return f'''{top('커리큘럼', '#curriculum', '중학교 2학년부터<br>C언어와 임베디드', '프로그램이 어떤 순서로 실행되고 데이터가 어떻게<br>저장되는지 처음부터 단계적으로 배웁니다.')}
<section class="pg-top"><div class="cols"><div class="pg-two">
  <figure class="pg-img tall appear"><img src="img/pages/embedded-car.jpg" width="768" height="960" alt="화면이 달린 보드로 임베디드 로봇카를 조립하는 손"></figure>
  <div class="appear"><h2 class="pg-h">{N('배우는 순서')}</h2>
  {rows([
      ('1', 'C언어', '코드를 쓰는 연습이라기보다 논리 구조를 이해하는 과정에 가깝습니다. 문법에서 자료구조까지 갑니다.'),
      ('2', '하드웨어 제어', 'C로 짠 코드를 보드에 올려 센서와 모터를 움직입니다.'),
      ('3', '임베디드 프로젝트', '센서와 하드웨어를 프로그램으로 제어해 실제로 동작하는 작품을 만듭니다.')]).replace('C로 짠 코드를 보드에 올려 센서와 모터를 움직입니다.', N('C로 짠 코드를 보드에 올려 센서와 모터를 움직입니다.'))}
  <h3 style="font-size:20px;font-weight:600;letter-spacing:-.025em;margin:36px 0 10px">이런 학생에게 권합니다</h3>
  <p>블록코딩이 익숙해진 학생<br>논리 문제를 좋아하는 학생<br>공학·IT 계열 진로에 관심 있는 학생</p></div>
</div></div></section>
<section class="sand"><div class="cols">
  <h2 class="pg-h">{N('학생들이 만든 임베디드 작품')}</h2>
  <div class="pg-sand appear">{rows([
      ('2023', '날씨의 천재', '센서가 감지한 온도에 맞춰 자동으로 열리고 닫히는 화분용 온실입니다. 생육 온도 아래로 내려가면 화분을 감싸고, 물이 필요하면 주인에게 알려 줍니다. 임베디드 SW 경진대회 우수상과 특별상을 받았습니다. ' + more('제작 이야기', 'embedded-sw-2023')),
      ('2024', '생활 속 문제를 푸는 IoT 작품', '계획서 예선을 통과한 두 팀이 발표 6분과 질의응답 6분을 치렀고 장려상, 아이디어상, 입선을 받았습니다. ' + more('대회 이야기', 'embedded-sw-2024'))]).replace('생활 속 문제를 푸는 IoT 작품', N('생활 속 문제를 푸는 IoT 작품'))}</div>
</div></section>
{faq(C_FAQ)}
{nexts([NX['awards'], NX['python']])}
{H.band()}'''

# ── 4. 자격증 ──
COS_FAQ = [
    ('급수는 어떻게 정하나요?',
     '학생마다 따로 정합니다. 엔트리를 얼마나 해 봤는지, 수업에서 얼마나 해결할 수 있는지를 확인한 뒤 맞는 급수로 준비합니다. COS는 4급부터 1급까지 있어 처음 준비하는 학생도 수준에 맞추어 도전할 수 있습니다.', ''),
    ('시험은 어디서 보나요?',
     '스타랩은 YBM 공인인증센터(ATC)라 특별시험을 편성해 학원 안에서 시험을 봅니다. 시험이 끝나면 바로 점수와 합격 여부가 나옵니다.', ''),
    ('COS를 마치면 무엇을 배우나요?',
     '로봇코딩 프라임 과정이 시작됩니다. COS를 준비하며 익힌 조건과 변수를 거리·색·힘 센서 값을 읽는 자율주행 코드에 바로 씁니다.',
     '<a class="pg-ln" href="robot-coding.html">로봇코딩 과정 보기</a>'),
    ('COS Pro는 언제 준비하나요?',
     '파이썬 기본 문법과 알고리즘을 배운 다음에 준비합니다.',
     '<a class="pg-ln" href="python.html">파이썬 과정 보기</a>'),
]
def cos():
    return f'''{top('커리큘럼', '#curriculum', '엔트리를 해 봤다면<br>첫 코딩 자격증은 COS입니다', '정규반 수업 안에서 COS 시험까지 준비합니다')}
<section class="pg-top"><div class="cols">
  <figure class="pg-img line appear"><img src="img/pages/campus-cos.jpg" width="1600" height="992" alt="왼쪽에 COS 문제, 오른쪽에 블록 편집기가 있는 스택업캠퍼스 화면"></figure>
  <p class="pg-cap">스타랩이 직접 만든 학습 시스템 스택업캠퍼스의 COS 문제 화면</p>
</div></section>
<section class="pg-top"><div class="cols"><div class="pg-two">
  <h2 class="pg-h">이렇게 준비합니다</h2>
  <div class="appear">{rows([
      ('1', '유형 분석', ''),
      ('2', '취약한 문제 집중 풀이', ''),
      ('3', '모의고사', '시험과 같은 화면에서 풀고 제출하면 바로 채점됩니다.')])}
  <p class="pg-after">수업에서 로봇을 움직이며 익힌 순서와 반복, 조건이 엔트리 문제를 풀 때 그대로 쓰입니다.</p></div>
</div></div></section>
<section class="pg-top"><div class="cols">
  <h2 class="pg-h">COS와 COS Pro는 무엇이 다른가요</h2>
  <div class="pg-tb appear"><table>
    <thead><tr><td></td><th scope="col">COS</th><th scope="col">COS Pro</th></tr></thead>
    <tbody>
      <tr><th scope="row">언어</th><td>엔트리, 스크래치</td><td>파이썬, C, C++, C#, 자바</td></tr>
      <tr><th scope="row">등급</th><td>1~4급</td><td>1~3급</td></tr>
      <tr><th scope="row">다루는 것</th><td>순차·반복·조건, 변수와 리스트, 입출력</td><td>디버깅, 함수 설계, 알고리즘 최적화</td></tr>
      <tr><th scope="row">시험</th><td colspan="2">둘 다 YBM이 주관하고 컴퓨터로 보는 실기 중심 시험입니다</td></tr>
      <tr><th scope="row">준비 과정</th><td><a class="pg-ln" href="robot-coding.html">로봇코딩 에센셜</a></td><td><a class="pg-ln" href="python.html">파이썬 · AI 로보틱스</a></td></tr>
    </tbody></table></div>
</div></section>
<section class="sand"><div class="cols">
  <h2 class="pg-h">{N('스타랩에서 본 시험 결과')}</h2>
  <ul class="pg-big appear">
    <li><span>2023년 8월 COS 1~4급</span><b>31명 전원 합격</b>{more('시험 준비 이야기', 'cos-2023')}</li>
    <li><span>2025년 봄 COS · COS Pro</span><b>응시자 전원 합격</b>{more('시험 준비 이야기', 'cos-2025')}</li>
  </ul>
</div></section>
{faq(COS_FAQ)}
{nexts([NX['robot'], NX['python']])}
{H.band()}'''

# ── 5. 대회 실적: home.py의 실적을 대회별로 다시 묶는다 ──
COMPS = [
    ('로봇대회', [
        ('FIRST LEGO League (FLL)', 'fll', ('FLL 퓨처 디자이너', 'FLL 전국대회'),
         '해마다 다른 주제로 로봇 미션과 연구 프로젝트를 함께 하는 로봇대회입니다. 로봇 프로그래밍뿐 아니라 아이디어를 발표하고 공유합니다.',
         [('2022 퓨처 디자이너 이야기', 'fll-2022')]),
        ('로보컵', 'robocup', ('로보컵 코리아 오픈',),
         '1997년에 시작된 국제 로봇대회입니다. 레스큐는 로봇이 센서로 상황을 읽고 스스로 판단해 재난 현장의 사람을 구하는 종목입니다.',
         [('2023 대회 이야기', 'robocup-2023'), ('2027 한국로보컵오픈에 출전하는 종목', 'robocup-korea-2027')]),
        ('로보텍스', 'robotex', ('로보텍스 아시아 챔피언십', '로보텍스 전국대회'),
         '에스토니아에서 시작된 로봇대회입니다. 로봇 스모는 원형 경기장에서 상대 로봇을 밀어내고, 포크레이스는 곡선 트랙을 달립니다.',
         [('2026 대회 준비 이야기', 'robotex-2026-prep'), ('2025 대회 이야기', 'robotex-2025'), ('2024 대회 이야기', 'robotex-2024')]),
        ('WRO', 'wro', ('WRO 코리아 오픈',),
         '85개국 이상에서 열리는 월드 로봇 올림피아드입니다. 프렌드십 챌린지는 만 10세까지 참가하는 부문입니다.',
         [('2023 대회 이야기', 'wro-2023')]),
        ('청소년 로보틱스 챌린지', None, ('청소년 로보틱스 챌린지',),
         '과학기술정보통신부 전국민 AI 경진대회의 한 종목입니다. 본선 미션과 로봇이 모두 대회장에서 공개됩니다.',
         [('2026 대회 이야기', 'robotics-challenge-award-2026')]),
    ]),
    ('정보올림피아드와 경시대회', [
        ('한국 정보올림피아드 (KOI)', 'koi', ('정보올림피아드(KOI)',),
         '전국의 초·중·고 학생이 컴퓨터 알고리즘과 문제해결 능력을 겨루는 대회입니다.',
         [('2025 금상 이야기', 'koi-gold')]),
        ('청소년 IT 경시대회', 'itc', ('청소년 IT 경시대회',),
         '프로그래밍 언어로 문제를 푸는 시험형 대회입니다.',
         [('2025 대회 이야기', 'it-contest-python')]),
        ('NYPC', 'nypc', ('NYPC',), '청소년 프로그래밍 대회입니다.', []),
    ]),
    ('공모전', [
        ('임베디드 SW 경진대회', 'esw', ('임베디드 SW 경진대회',),
         '센서와 하드웨어를 프로그램으로 제어해 실제로 동작하는 작품을 만드는 대회입니다.',
         [('2024 대회 이야기', 'embedded-sw-2024'), ('2023 대회 이야기', 'embedded-sw-2023')]),
        ('한국코드페어', 'kcf', ('한국코드페어',),
         '과학기술정보통신부가 주최하는 청소년 SW 대회입니다. 스타랩 학생들은 SW공모전에 나갑니다.',
         [('AI 간호 보조 시스템을 만든 학생 이야기', 'why-coding-with-ai')]),
        ('교내 과학발명품경진대회', None, ('교내 과학발명품경진대회',),
         '', []),
    ]),
]
NEW_ABOUT = {'NYPC', '청소년 IT 경시대회'}

def results(names):
    """home.AWARDS(카드)·home.MORE(연도별)에서 이 대회의 줄만 연도 내림차순으로"""
    out = [(y, d, r, n) for y, n, r, d in H.AWARDS if n in names]
    out += [(y, p, r, n) for y, rs in H.MORE for n, p, r in rs if n in names]
    many = len({n for *_, n in out}) > 1
    label = {'FLL 퓨처 디자이너': '퓨처 디자이너', 'FLL 전국대회': '전국대회', '로보텍스 아시아 챔피언십': '아시아 챔피언십', '로보텍스 전국대회': '전국대회'}
    out.sort(key=lambda t: -int(t[0]))
    lis = ''
    for y, p, r, n in out:
        where = ' · '.join(x for x in [label.get(n, n) if many else '', p] if x)
        lis += f'<li><i>{y}</i><span><b>{r}</b>' + (f'<br><small>{where}</small>' if where else '') + '</span></li>'
    return f'<ul class="pg-res">{lis}</ul>', len(out)

AW_FAQ = [
    ('대회 준비는 어떻게 하나요?',
     '정답을 주지 않습니다. 바퀴 크기, 축간거리, 무게처럼 설계 선택지마다 장단점을 설명하고 결정은 학생이 합니다. 주행 영상을 분석하며 로봇과 프로그램을 계속 고칩니다.',
     more('자율주행 로봇 한 대가 완성되기까지', 'robotex-2026-prep')),
    ('공모전 주제는 누가 정하나요?',
     '학생이 정합니다. 궁금한 것, 만들어 보고 싶은 것을 학생이 가져오면 거기서 시작하고, 학원은 그 아이디어를 함께 다듬어 결과물이 완성될 때까지 돕습니다.',
     more('과학·SW 공모전은 왜 여름방학에 준비하나요?', 'contests-summer')),
    ('어떤 대회에 나갈 수 있나요?',
     '국제 로봇대회, 파이썬·C언어로 문제를 푸는 프로그래밍 경진대회, 자유 주제로 작품을 내는 공모전이 있습니다. 경진대회 준비반은 초등 2학년부터 고등학교 3학년까지 들을 수 있고 대회반은 Lv6부터 편성합니다.',
     more('청소년이 참가할 수 있는 코딩·로봇대회에는 무엇이 있나요?', 'contests-list')),
]
def awards():
    body, used = '', 0
    for g, comps in COMPS:
        body += f'<h2 class="pg-h">{N(g) if g != "공모전" else g}</h2><div class="pg-comps">'
        for name, lg, names, about, links in comps:
            res, k = results(names); used += k
            img = f'<img src="{H.LG[lg]}" alt="">' if lg else ''
            ln = ''.join(f'<a href="{post(s)}">{t}</a>' for t, s in links)
            ab = N(about) if name in NEW_ABOUT else about
            body += (f'<article class="pg-comp"><div class="lo">{img}</div><div><h3>{name}</h3>' + (f'<p class="pg-ab">{ab}</p>' if about else '')
                     + (f'<div class="ln">{ln}</div>' if ln else '') + f'</div>{res}</article>')
        body += '</div>'
    total = len(H.AWARDS) + sum(len(r) for _, r in H.MORE)
    assert used == total, f'대회별 쪽에 빠진 실적이 있음: {used}/{total} (COMPS의 대회 이름을 맞출 것)'
    return f'''{top('대회·실적', '#record', '7년 연속 전국대회 수상<br>세계대회 진출 10회', '')}
<section class="pg-top"><div class="cols">{body}</div></section>
{faq(AW_FAQ)}
{nexts([NX['robot'], NX['c']])}
{H.band()}'''

# ── 6. 오시는 길 ──
MAPS = [('네이버 지도', 'https://map.naver.com/p/entry/place/1851033882'), ('카카오맵', 'https://place.map.kakao.com/1836797483'),
        ('구글 지도', 'https://www.google.com/maps?cid=6081976291724688152')]
def visit():
    maps = H.btns(*[H.pill(t, h, 'ghost') for t, h in MAPS])
    iframe = re.search(r'<div class="mapbox">.*?</div>', H.sample(), re.S).group(0)
    return f'''{top('스타랩코딩학원 광진점', '', '구의동 대한빌딩 2층<br>오시는 길', '올림픽대교 북단사거리 아트박스 건물입니다', maps)}
<section class="pg-top"><div class="cols"><div class="pg-two">
  <figure class="pg-img tall keep appear"><img src="img/pages/building.jpg" width="768" height="960" alt="1층에 아트박스가 있는 대한빌딩. 2층에 스타랩코딩학원이 있다"></figure>
  <div class="appear"><h2 class="pg-h">서울특별시 광진구 광나루로 602<br>대한빌딩 2층 201호</h2>
  {rows([
      ('버스', '광장자이아파트 정류장', '걸어서 1분입니다.'),
      ('지하철', '2호선 강변역 1번 출구', '학원까지 889m입니다.'),
      ('자가용', '건물 뒤편 지상·타워 주차장', '주차비가 발생합니다.'),
      ('가까운 학교', '양진초등학교 · 양진중학교', '두 학교 근처에 있습니다.')]).replace('<p>학원까지 889m입니다.</p>', f'<p>{N("학원까지 889m입니다.")}</p>').replace('<p>두 학교 근처에 있습니다.</p>', '')}
  <h3 style="font-size:20px;font-weight:600;letter-spacing:-.025em;margin:36px 0 12px">{N('운영 시간')}</h3>
  <dl class="pg-hours"><dt>화~금</dt><dd>13:00 ~ 20:30</dd><dt>토</dt><dd>10:00 ~ 17:00</dd><dt>일</dt><dd>13:00 ~ 17:00</dd><dt>월</dt><dd>휴무</dd></dl>
  <p class="pg-after">상담과 샘플클래스는 예약 후 진행합니다.</p></div>
</div></div></section>
<section class="pg-top"><div class="cols">{iframe}</div></section>
<section class="sand"><div class="cols"><div class="pg-two">
  <h2 class="pg-h" style="margin:0">{N('어느 동네에서 오나요')}</h2>
  <p class="pg-q" style="margin:0">{N('광장동과 구의동에서 다니는 학생이 가장 많습니다.<br>자양동과 중곡동에서도 오고 송파구와 강동구, 동대문구에서 오는 학생도 있습니다.')}</p>
</div></div></section>
{H.band()}'''

# ── 문서로 묶기 ──
PAGES = [  # 주소, 제목, 설명(80자 이내), 본문, 메뉴에서 켜 둘 칸, 경로 이름, 묻는 말
    ('robot-coding.html', '광진구 로봇코딩학원 | 유치부~초등 레고 로봇코딩 · 스타랩코딩학원',
     '광진구 구의동 스타랩코딩학원 로봇코딩. 유치부 심플머신부터 초등 스파이크 에센셜·프라임까지 학년별로 배우는 것과 만드는 작품.', robot, 'curriculum', '로봇코딩', ROBOT_FAQ),
    ('python.html', '광진구 파이썬학원 | 초등 5학년부터 파이썬 · 스타랩코딩학원',
     '광진구 구의동 스타랩코딩학원 파이썬. 초등 5학년부터 기본 문법과 알고리즘, COS Pro, 로봇 제어까지 이어지는 수업 순서.', python, 'curriculum', '파이썬', PY_FAQ),
    ('c-embedded.html', '중학생 C언어·임베디드 수업 | 광진구 스타랩코딩학원',
     '광진구 구의동 스타랩코딩학원 C언어·임베디드. 중학교 2학년부터 배우는 순서와 학생들이 만든 임베디드 작품, 공모전 준비.', cembedded, 'curriculum', 'C언어 · 임베디드', C_FAQ),
    ('cos.html', '초등 코딩자격증 COS·COS Pro 준비 | 광진구 스타랩코딩학원',
     '초등 코딩자격증 COS와 COS Pro의 차이, 스타랩코딩학원 광진점에서 준비하는 방법과 응시자 전원 합격 결과.', cos, 'curriculum', 'COS 자격증', COS_FAQ),
    ('awards.html', '로봇대회·코딩대회 수상 실적 | 광진구 스타랩코딩학원',
     '스타랩코딩학원 광진점 대회별 실적. FLL·로보컵·로보텍스·WRO·정보올림피아드(KOI) 등 2020~2026년 수상 내역.', awards, 'record', '대회별 실적', AW_FAQ),
    ('visit.html', '오시는 길 | 광진구 구의동 스타랩코딩학원 광진점',
     '스타랩코딩학원 광진점 오시는 길. 광진구 광나루로 602 대한빌딩 2층 201호(구의동). 버스·지하철·주차와 운영 시간.', visit, None, '오시는 길', None),
]
def strip(t): return html.unescape(re.sub(r'<[^>]+>', '', t)).strip()

def head_ld(path, crumb, qa):
    """검색엔진이 읽는 경로와 묻는 말. 화면에 보이는 것과 같은 글만 넣는다"""
    out = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "스타랩코딩학원 광진점", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": f"{SITE}/{path}"}]}]
    if qa:
        out.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a, _ in qa]})
    return out

def doc(HEAD, ENDPOINT, body, current):
    main = f'<style>{CSS}</style>\n' + body()
    return H.relink(H.shell(HEAD, ENDPOINT, main, start='', current=current), './', '')
