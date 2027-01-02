// 스타랩코딩학원 광진점 홈페이지 - 샘플클래스 신청 받기
// 사이트(sample.html)에서 보낸 신청을 '스타랩 통합관리' 구글 시트의 '명단Metadata'(상담인명부) 맨 아래에 한 줄 추가하고, 학원 메일로 알린다.
// 원장 구글 계정(script.google.com)의 프로젝트 "광진점 홈페이지 신청"에 붙여 넣어 웹앱으로 배포한다.
// 배포: 실행 계정 = 나, 액세스 = 모든 사용자. 배포 주소를 build.py의 FORM_ENDPOINT에 넣는다.

const TO = 'darren.kim@star-lab.co.kr';
const BOOK_ID = '1fF23hLKdMa_a9sF-ezPn4eOi_A1-5TSwjbKhlWgNoH0';   // 스타랩 통합관리
const TAB = '명단Metadata';
const REF_BOOK_ID = '1I1aI4I5FTgV6jH2TurtAYZt45jmIZKr-POmOguZE4t4';   // 스타랩 소개 링크 (원장 전용: 링크 값 | 소개한 분)
// 명단Metadata 열: 번호 | 학생이름 | 학생 나이(해당년도 기준, 세는 나이) | 전화 번호 | 날짜(9월 30일) | 접근 경로 | 특이사항
// 유입(2026-11-19 원장): 사이트가 방문 경로(p.src)를 같이 보내면 특이사항 끝에 '유입: …', 메일에 '유입 경로: …'로 적는다. 신청자가 적는 칸은 없다
// 태어난 해(2026-12-31 원장): 신청서가 p.birth(4자리)를 보내면 나이를 '올해 - 태어난 해 + 1'로 셈하고 특이사항·메일에 'OOOO년생'을 적는다. 7세보다 어리면 적지 않고 error 'young'. birth가 없는 옛 화면은 전처럼 학년으로 셈한다
// 체험 희망 날짜(2027-01-02 원장): 신청서가 p.wish('1월 9일(토) 오전 11:30'·'날짜 미정')를 보내면 특이사항·메일에 '희망 날짜'로 적는다. 전화로 확인한 뒤 확정하므로 예약 칸에는 적지 않는다. wish가 없는 옛 화면은 전처럼 요일·시간으로 적는다
// 막는 장치(2026-12-22): 이름·학년은 수식으로 돌지 않게 글자로만 적는다. 신청이 몰리면(한 시간 HOUR_MAX·하루 DAY_MAX 초과) 상담인명부 대신
//   원장 드라이브의 '스타랩 밀린 신청' 시트에 적고, 메일은 한 통으로 묶는다. 시트에 적혔으면 메일이 실패해도 신청한 분께는 '접수됨'으로 답한다
// 고칠 때: 코드 전체 교체 → 저장 → setup 한 번 실행(권한 확인) → 배포 관리 → 연필 → 버전 '새 버전' → 배포 (주소 유지). 웹앱 주소를 열어 VER 확인

const VER = '2027-01-02';
const HOUR_MAX = 15, DAY_MAX = 40;        // 상담인명부에 바로 적는 신청 수 (보통 하루 0~3건)
const SPILL_MAX = 2000;                   // 하루에 따로 적는 신청 수. 이것도 넘으면 화면에 전화번호 안내가 뜬다
const SPILL_NAME = '스타랩 밀린 신청';
const SPILL_HEAD = ['받은 시각', '학생이름', '학생 나이', '전화 번호', '날짜', '접근 경로', '특이사항'];
const BUNDLE_MS = 3 * 60 * 60 * 1000;     // 몰릴 때 묶음 메일 간격

function doGet() { return ContentService.createTextOutput('alive (홈페이지 신청 ' + VER + ')'); }

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) || '{}';
    if (raw.length > 20000) return out({ ok: false, error: 'invalid' });
    const p = JSON.parse(raw);
    if (p.website) return out({ ok: true });            // 자동 등록 차단용 숨은 칸
    return p.kind === 'bootcamp' ? bootcamp(p) : sample(p);   // 부트캠프: bootcamp.html, 2026-12-06
  } catch (err) {
    console.error(err && err.stack || err);
    return out({ ok: false, error: 'server' });
  }
}

// 샘플클래스 신청
function sample(p) {
  const v = {
    name: cell(p.name, 30), grade: cell(p.grade, 10), phone: clip(p.phone, 13),
    exp: clip(p.exp, 60), days: clip(p.days, 30), times: clip(p.times, 80), wish: clip(p.wish, 80), memo: clip(p.memo, 500),
    ref: String(p.ref || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 20), refname: clip(p.refname, 40)
  };
  if (!v.name || !v.grade || !/^01\d-?\d{3,4}-?\d{4}$/.test(v.phone) || !p.agree || !p.confirm) {
    return out({ ok: false, error: 'invalid' });
  }
  const now = new Date();
  const birth = /^20\d\d$/.test(p.birth) ? Number(p.birth) : 0;
  if (birth) {
    v.age = Number(Utilities.formatDate(now, 'Asia/Seoul', 'yyyy')) - birth + 1;   // 세는 나이
    if (v.age < 7) return out({ ok: false, error: 'young' });
  }
  const born = birth ? [birth + '년생'] : [];
  v.refwho = who(v.ref);
  const from = source(p.src, now);
  const hope = v.wish ? ['희망 날짜: ' + v.wish] : ['가능 요일: ' + v.days, '희망 시간: ' + v.times];
  const note = ['홈페이지 샘플클래스 신청'].concat(born, [v.grade, '경험: ' + v.exp], hope)
    .concat(v.memo ? ['남기신 말씀: ' + v.memo] : []).concat(intro(v) ? ['소개: ' + intro(v)] : []).concat(from ? ['유입: ' + from] : []).join(', ');

  return save(v, now, note, {
    subject: '[홈페이지] ' + (intro(v) ? '소개 ' : '') + '샘플클래스 신청 - ' + v.name + ' (' + v.grade + ')',
    body: [
      '광진점 홈페이지로 샘플클래스 신청이 들어왔습니다.',
      '',
      '학생 이름: ' + v.name,
      '학년: ' + v.grade + (birth ? ' (' + birth + '년생)' : ''),
      '보호자 연락처: ' + v.phone,
      '코딩·로봇 경험: ' + v.exp
    ].concat(hope, [
      '남기신 말씀: ' + (v.memo || '-'),
      '소개해 주신 분: ' + (intro(v) || '-'),
      '유입 경로: ' + (from || '-'),
      '',
      '신청 시각: ' + Utilities.formatDate(now, 'Asia/Seoul', 'yyyy-MM-dd HH:mm'),
      '스타랩 통합관리 > 명단Metadata 맨 아래에 기록했습니다.'
    ]).join('\n')
  });
}

// 부트캠프 신청 (2026-12-06 원장): 샘플클래스와 같은 명단Metadata에 한 줄, 특이사항 앞에 '홈페이지 부트캠프 신청'.
// 신청자가 고른 '알게 된 경로'(원장 "경로확인용 질문")와 사이트가 잡은 유입 경로를 둘 다 적는다
function bootcamp(p) {
  const v = {
    name: cell(p.name, 30), school: clip(p.school, 20), grade: cell(p.grade, 10), phone: clip(p.phone, 13),
    exp: clip(p.exp, 60), how: clip(p.how, 80), memo: clip(p.memo, 500),
    ref: String(p.ref || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 20), refname: ''
  };
  if (!v.name || !v.grade || !v.school || !/^01\d-?\d{3,4}-?\d{4}$/.test(v.phone) || !v.how || !p.agree) {
    return out({ ok: false, error: 'invalid' });
  }
  v.refwho = who(v.ref);
  const now = new Date();
  const from = source(p.src, now);
  const note = ['홈페이지 부트캠프 신청', v.school + ' ' + v.grade, '경험: ' + (v.exp || '-'), '알게 된 경로: ' + v.how]
    .concat(v.memo ? ['남기신 말씀: ' + v.memo] : []).concat(intro(v) ? ['소개: ' + intro(v)] : []).concat(from ? ['유입: ' + from] : []).join(', ');

  return save(v, now, note, {
    subject: '[홈페이지] 부트캠프 신청 - ' + v.name + ' (' + v.school + ' ' + v.grade + ')',
    body: [
      '광진점 홈페이지로 초등 로봇 부트캠프 신청이 들어왔습니다.',
      '',
      '학생 이름: ' + v.name,
      '학교·학년: ' + v.school + ' ' + v.grade,
      '학부모 연락처: ' + v.phone,
      '로봇·코딩 경험: ' + (v.exp || '-'),
      '알게 된 경로(신청자 선택): ' + v.how,
      '남기신 말씀: ' + (v.memo || '-'),
      '소개 링크: ' + (intro(v) || '-'),
      '유입 경로(자동): ' + (from || '-'),
      '',
      '신청 시각: ' + Utilities.formatDate(now, 'Asia/Seoul', 'yyyy-MM-dd HH:mm'),
      '스타랩 통합관리 > 명단Metadata 맨 아래에 기록했습니다.'
    ].join('\n')
  });
}

// 시트에 적고 메일로 알린다. 답은 시트에 적혔는지로만 정한다
function save(v, now, note, mail) {
  const props = PropertiesService.getScriptProperties();
  const row = [v.name, v.age ? String(v.age) : age(v.grade), v.phone, Utilities.formatDate(now, 'Asia/Seoul', 'M월 d일'), '온라인문의', note];
  let spill = null, t = { quiet: false, left: 0 };
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const n = quota(props, now);
    const here = n.hour < HOUR_MAX && n.day < DAY_MAX;
    if (!here && n.spill >= SPILL_MAX) return out({ ok: false, error: 'busy' });
    if (here) { n.hour++; n.day++; } else n.spill++;
    props.setProperty('QUOTA', JSON.stringify(n));        // 먼저 센다. 여기서 막히면 적지 않고 실패로 답한다
    if (here) {
      const sh = SpreadsheetApp.openById(BOOK_ID).getSheetByName(TAB);
      sh.appendRow([nextNo(sh)].concat(row).map(plain));
    } else {
      const sh = spillSheet(props);
      sh.appendRow([Utilities.formatDate(now, 'Asia/Seoul', 'yyyy-MM-dd HH:mm')].concat(row).map(plain));
      spill = { count: n.spill, url: sh.getParent().getUrl() };
    }
    SpreadsheetApp.flush();
    try { t = tally(props, now, spill); } catch (err) { console.error(err && err.stack || err); }   // 이미 적었으니 여기서 막혀도 접수된 것
  } finally {
    lock.releaseLock();
  }
  if (!t.quiet) { try { notify(props, mail, spill, t.left); } catch (err) { console.error(err && err.stack || err); } }
  return out({ ok: true });
}

// 이번에 메일을 보낼지(quiet면 안 보냄)와, 메일로 아직 안 알린 '따로 적은 신청' 수(left). 잠금 안에서 정해 묶음 메일이 겹치지 않게 한다
function tally(props, now, spill) {
  if (spill) props.setProperty('SPILL_URL', spill.url);
  const left = (Number(props.getProperty('SPILL_LEFT')) || 0) + (spill ? 1 : 0);
  const quiet = !!spill && now.getTime() - (Number(props.getProperty('SPILL_MAIL')) || 0) < BUNDLE_MS;
  if (quiet) props.setProperty('SPILL_LEFT', String(left));
  else {
    if (spill) props.setProperty('SPILL_MAIL', String(now.getTime()));
    if (left) props.deleteProperty('SPILL_LEFT');
  }
  return { quiet: quiet, left: left };
}

// 이번 시간·오늘 적은 수. 시간이나 날이 바뀌면 0부터
function quota(props, now) {
  const h = Utilities.formatDate(now, 'Asia/Seoul', 'yyyy-MM-dd HH'), d = h.slice(0, 10);
  const saved = props.getProperty('QUOTA') || '{}';       // 읽지 못하면 그대로 실패시킨다 (세지 못한 채 받지 않는다)
  let n = {};
  try { n = JSON.parse(saved) || {}; } catch (e) {}
  const same = n.d === d;
  return { h: h, d: d, hour: n.h === h ? Number(n.hour) || 0 : 0, day: same ? Number(n.day) || 0 : 0, spill: same ? Number(n.spill) || 0 : 0 };
}

// '스타랩 밀린 신청' 시트. 없거나 지워졌으면 원장 드라이브에 새로 만든다. 잠깐 안 열리는 것이면 새로 만들지 않고 실패시킨다 (시트가 여러 개로 갈리지 않게)
function spillSheet(props) {
  const id = props.getProperty('SPILL_ID');
  if (id) {
    try { return SpreadsheetApp.openById(id).getSheets()[0]; } catch (e) {
      if (!/permission|not found|missing|deleted|권한|찾을 수 없|삭제/i.test(String(e && e.message))) throw e;
    }
  }
  const book = SpreadsheetApp.create(SPILL_NAME), sh = book.getSheets()[0];
  sh.getRange(1, 1, sh.getMaxRows(), SPILL_HEAD.length).setNumberFormat('@');
  sh.getRange(1, 1, 1, SPILL_HEAD.length).setValues([SPILL_HEAD]).setFontWeight('bold');
  sh.setFrozenRows(1);
  props.setProperty('SPILL_ID', book.getId());
  return sh;
}

// 메일. 몰릴 때는 3시간에 한 통. 그사이 따로 적은 신청이나 못 나간 메일이 있었으면 다음 메일 첫머리에 적는다
function notify(props, mail, spill, left) {
  const miss = Number(props.getProperty('MAIL_MISS')) || 0, head = [];
  if (miss) head.push('앞서 메일이 나가지 못한 신청이 ' + miss + '건 있습니다. 상담인명부 맨 아래를 확인해 주세요.');
  if (spill) {
    mail = {
      subject: '[홈페이지] 신청이 몰리고 있습니다 - 따로 적은 신청 ' + left + '건',
      body: [
        '홈페이지 신청이 한 시간 ' + HOUR_MAX + '건 또는 하루 ' + DAY_MAX + '건을 넘어, 넘은 신청은 상담인명부 대신 따로 적고 있습니다.',
        '',
        '지난번에 알린 뒤 따로 적은 신청: ' + left + '건 (오늘 모두 ' + spill.count + '건)',
        '\'' + SPILL_NAME + '\' 시트: ' + spill.url,
        '',
        '진짜 신청이 섞여 있을 수 있으니 확인해 주세요. 신청한 분께는 접수된 것으로 보입니다.',
        '몰리는 동안 이 메일은 3시간에 한 번만 보냅니다. 그사이에도 더 적힐 수 있으니 오늘 안에 시트를 한 번 더 봐 주세요.'
      ].join('\n')
    };
  } else if (left) {
    head.push('신청이 몰렸을 때 따로 적어 둔 신청이 ' + left + '건 더 있습니다: ' + (props.getProperty('SPILL_URL') || SPILL_NAME));
  }
  try {
    MailApp.sendEmail({ to: TO, subject: mail.subject, name: '스타랩 광진점 홈페이지', body: head.concat(head.length ? [''] : [], mail.body).join('\n') });
  } catch (err) {
    console.error(err && err.stack || err);
    if (left) props.setProperty('SPILL_LEFT', String((Number(props.getProperty('SPILL_LEFT')) || 0) + left));
    if (spill) props.deleteProperty('SPILL_MAIL'); else props.setProperty('MAIL_MISS', String(miss + 1));
    return;
  }
  if (miss) props.deleteProperty('MAIL_MISS');
}

// 소개: 소개 링크로 왔으면 '소개한 분 (링크 값)', 직접 적었으면 적은 이름
function intro(v) {
  const link = v.ref ? (v.refwho ? v.refwho + ' (링크 ' + v.ref + ')' : '링크 ' + v.ref) : '';
  return [link, v.refname].filter(String).join(' / ');
}

// 링크 값 → 소개한 분. '스타랩 소개 링크' 시트 첫 탭의 A열(링크 값)·B열(소개한 분)에서 찾는다. 못 찾으면 빈칸
function who(ref) {
  if (!ref) return '';
  try {
    const rows = SpreadsheetApp.openById(REF_BOOK_ID).getSheets()[0].getDataRange().getValues();
    for (let i = 1; i < rows.length; i++) {
      if (String(rows[i][0]).trim().toLowerCase() === ref.toLowerCase()) return String(rows[i][1]).trim();
    }
  } catch (e) {}
  return '';
}

// 유입 경로: 사이트가 보낸 방문 기록을 읽기 쉬운 말로. l = 마지막으로 들어온 길, f = 처음 들어온 길(다를 때만 덧붙임).
// 사이트가 안 보냈으면(옛 화면) 빈칸, 보냈는데 길을 모르면 '확인 안 됨'. 신청한 날과 다른 날의 방문이면 날짜를 붙인다
function source(src, now) {
  if (!src || typeof src !== 'object') return '';
  const l = touch(src.l), f = touch(src.f);
  if (!l) return '확인 안 됨';
  let s = l.label + (l.unknown ? '' : when(l, now));
  if (f && !f.unknown && f.label !== l.label) s += ' / 첫 방문 ' + f.label + when(f, now);
  return s.slice(0, 200);
}

// 방문 기록 하나 → 이름. 주소 꼬리표(utm)가 있으면 그것, 없으면 직전 사이트, 없으면 앱 표시
function touch(t) {
  if (!t || typeof t !== 'object') return null;
  const s = tidy(t.s), h = tidy(t.h).toLowerCase(), a = tidy(t.a).toLowerCase();
  let label = '';
  if (s) {
    const tag = [s, tidy(t.m), tidy(t.c), tidy(t.n)].filter(String).join('/');
    const known = { 'daangn': '당근 광고', 'naver_blog': '네이버 블로그 버튼', 'chatgpt': '챗GPT 광고', 'chatgpt.com': '챗GPT' }[s.toLowerCase()];
    label = known ? known + ' [' + tag + ']' : '꼬리표 ' + tag;
    // 네이버 검색광고 자동 추적(2026-12-15 원장 "해봐"): q = 실제 친 검색어(n_query), k = 등록 키워드(n_keyword)
    const q = tidy(t.q), k = tidy(t.k);
    if (q) label += " 검색어 '" + q + "'";
    if (k && k !== q) label += ' (키워드 ' + k + ')';
  } else if (h) {
    label = site(h);
  } else if (a) {
    label = { kakaotalk: '카카오톡으로 받은 링크', naver: '네이버 앱', daum: '다음 앱', instagram: '인스타그램 앱', facebook: '페이스북 앱', daangn: '당근 앱' }[a] || '';
  }
  if (!label) return t.d ? { label: '확인 안 됨(주소 입력·문자 링크 등)', t: 0, unknown: true } : null;
  return { label: label, t: Number(t.t) || 0 };
}

// 직전 사이트 주소 → 이름
function site(h) {
  const rules = [
    [/(^|\.)gemini\.google\.com$/, '제미나이'], [/(^|\.)(chatgpt\.com|openai\.com)$/, '챗GPT'], [/(^|\.)perplexity\.ai$/, '퍼플렉시티'],
    [/(^|\.)claude\.ai$/, 'Claude'], [/(^|\.)copilot\.microsoft\.com$/, '코파일럿'],
    [/(^|\.)search\.naver\.com$/, '네이버 검색'], [/(^|\.)(place|map)\.naver\.com$/, '네이버 플레이스·지도'],
    [/(^|\.)blog\.naver\.com$/, '네이버 블로그'], [/(^|\.)cafe\.naver\.com$/, '네이버 카페'], [/(^|\.)naver\.com$/, '네이버'],
    [/(^|\.)google\.[a-z.]+$/, '구글 검색'], [/(^|\.)bing\.com$/, '빙 검색'], [/(^|\.)daum\.net$/, '다음'],
    [/(^|\.)map\.kakao\.com$/, '카카오맵'], [/(^|\.)kakao\.com$/, '카카오'],
    [/(^|\.)star-lab\.co\.kr$/, '스타랩 본사 홈페이지'], [/(^|\.)daangn\.com$/, '당근'],
    [/(^|\.)instagram\.com$/, '인스타그램'], [/(^|\.)facebook\.com$/, '페이스북'], [/(^|\.)threads\.(net|com)$/, '스레드'],
    [/(^|\.)(youtube\.com|youtu\.be)$/, '유튜브']
  ];
  for (let i = 0; i < rules.length; i++) if (rules[i][0].test(h)) return rules[i][1] + ' (' + h + ')';
  return h;
}

// 신청한 날과 다른 날에 들어온 길이면 ' (11/18 방문)'
function when(x, now) {
  if (!x.t) return '';
  const d = Utilities.formatDate(new Date(x.t), 'Asia/Seoul', 'M/d');
  return d === Utilities.formatDate(now, 'Asia/Seoul', 'M/d') ? '' : ' (' + d + ' 방문)';
}

// 사이트가 보낸 값 다듬기: 쉼표·줄바꿈은 빈칸으로, 60자까지
function tidy(x) { return String(x == null ? '' : x).replace(/[,\r\n]+/g, ' ').trim().slice(0, 60); }

// 학년 → 세는 나이 (7세=7, 초1=8 … 초6=13, 중1=14 … 중3=16). 명단Metadata 기존 기록과 같은 기준
function age(grade) {
  if (grade === '7세') return '7';
  const m = /^(초|중)(\d)$/.exec(grade);
  if (!m) return grade;
  return String(Number(m[2]) + (m[1] === '초' ? 7 : 13));
}

// 맨 아래 기록의 번호 + 1
function nextNo(sh) {
  const last = sh.getLastRow();
  const col = sh.getRange(Math.max(1, last - 30), 1, Math.min(31, last), 1).getValues();
  for (let i = col.length - 1; i >= 0; i--) {
    const n = Number(String(col[i][0]).trim());
    if (n > 0) return n + 1;
  }
  return '';
}

function clip(s, n) { return String(s || '').replace(/[\r\n]+/g, ' ').trim().slice(0, n); }
// 시트 칸에 그대로 들어가는 값(이름·학년): 맨 앞의 = + - @ 를 떼어 수식이 되지 않게
function cell(s, n) { return clip(s, n).replace(/^[\s=+\-@＝＋－＠]+/, ''); }
// 그래도 남은 것이 있으면 따옴표를 붙여 글자로 적는다
function plain(x) { return typeof x === 'string' && /^\s*[=+\-@＝＋－＠]/.test(x) ? "'" + x : x; }
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

// 처음 한 번 실행: 권한 허용 확인 (시트에는 아무것도 쓰지 않음)
function setup() {
  const sh = SpreadsheetApp.openById(BOOK_ID).getSheetByName(TAB);
  Logger.log('명단Metadata 마지막 줄: ' + sh.getLastRow() + ', 다음 번호: ' + nextNo(sh));
  Logger.log('메일 남은 하루 발송량: ' + MailApp.getRemainingDailyQuota());
  Logger.log('오늘 적은 수: ' + JSON.stringify(quota(PropertiesService.getScriptProperties(), new Date())));
}
