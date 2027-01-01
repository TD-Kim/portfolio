"""프리랜서 제안용 이력서·기술경력서·스킬인벤토리 PDF 를 만든다.

    python3 tools/freelance/build.py          # tools/freelance/out/*.html 생성
    node tools/career_pdf/render.js ...       # 대신 아래 render.js 사용
    node tools/freelance/render.js            # out/*.pdf 생성

- 회사 프로젝트 내용은 tools/career_pdf/build.py(경력기술서 원문)를 그대로 가져온다.
- 개인 프로젝트·학력·자격은 data.json 에서 가져온다. 추측으로 채우지 않는다.
- 사진(photo.png)과 생년월일·연락처·주소는 저장소가 공개라서 private.json(커밋 안 함)에서만 읽는다.
  둘 다 커밋하지 않는다. 없으면 빈칸으로 둔다.
"""
import html
import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

D = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
_argv = sys.argv
sys.argv = ["build.py", str(OUT)]  # career_pdf/build.py 는 실행되면 career.html 을 쓴다. out/ 에 버린다
CAREER = runpy.run_path(str(ROOT / "tools" / "career_pdf" / "build.py"))
sys.argv = _argv
(OUT / "career.html").unlink(missing_ok=True)

P = {}
if (HERE / "private.json").exists():
    P = json.loads((HERE / "private.json").read_text(encoding="utf-8"))

AS_OF = (2026, 12)  # 경력 계산 기준 월
e = html.escape


def blank(key: str) -> str:
    v = P.get(key)
    return e(v) if v else '<span class="blank">&nbsp;</span>'


# ---------- 회사 프로젝트 (경력기술서 원문 + 발주처·근무회사·역할) ----------
META = {  # 프로젝트 번호 → (발주처, 근무회사, 역할)
    8: ("병무청", "에니아소프트", "개발 (레거시 전환·배치·SQL 튜닝)"),
    7: ("에이치에스 컴퍼니 (자사 서비스)", "에이치에스 컴퍼니", "2인 팀, 본인이 설계·개발·배포·운영 주도"),
    6: ("에이치에스 컴퍼니", "에이치에스 컴퍼니", "개발 (프론트엔드·백엔드·배포)"),
    5: ("국가정보자원관리원", "님버스테크", "개발 (운영 자동화)"),
    4: ("DB손해보험", "님버스테크", "개발 (RPA)"),
    3: ("정관장", "대신네트웍스", "유지보수"),
    2: ("K-water", "삼양데이타시스템", "개발"),
}
WORK = [p for p in CAREER["projects"] if p[0] in META]  # 1번(교육과정 프로젝트)은 경력에서 뺀다


def ym(s: str):
    y, m = s.strip()[:7].split("-")
    return int(y), int(m)


def months(period: str) -> set:
    a, b = period.split("~")
    s = ym(a)
    end = AS_OF if "진행" in b else ym(b)
    out, (y, m) = set(), s
    while (y, m) <= end:
        out.add((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def fmt_months(n: int) -> str:
    y, m = divmod(n, 12)
    return f"{y}년 {m}개월" if y else f"{m}개월"


ALL_MONTHS = set().union(*(months(p[2]) for p in WORK))
TOTAL = fmt_months(len(ALL_MONTHS))
FIRST = min(ALL_MONTHS)


def period_label(period: str) -> str:
    a, b = period.split("~")
    a = a.strip()[:7].replace("-", ".")
    b = "현재" if "진행" in b else b.strip()[:7].replace("-", ".")
    return f"{a} ~ {b}"


# ---------- AX 관련 프로젝트 (개인·대회·강의 실습) ----------
AX = [
    ("포트폴리오 AI 챗봇 개발·운영", "2026.11 ~ 운영 중", "개인 프로젝트", "단독 수행 (기획·개발·배포·운영)",
     "Python, Streamlit, Claude API (Anthropic SDK, Tool Use, 프롬프트 캐싱), GitHub Actions, Playwright, GoatCounter, Claude Code",
     ["경력 자료를 도구(Tool Use)로 직접 조회해 답하는 Q&A 에이전트 설계·구현 (자료에 없는 내용은 답하지 않도록 프롬프트·도구 설계)",
      "프롬프트 캐싱 적용으로 API 비용을 캐시 미적용 대비 약 절반으로 절감 (실측)",
      "서명·마감일이 들어간 초대 코드로 접근 제어, 메시지·질문 수·도구 호출 횟수 한도로 비용 폭주 방지",
      "프롬프트 인젝션 대응: 메일 전송은 방문자 확인 후에만 되도록 코드로 강제, 헤더 주입·시스템 프롬프트 노출 차단",
      "관리자 화면 개발: 초대 링크 발급·회수, 대화 기록, 방문 통계, 메일",
      "운영 자동화: GitHub Actions로 매일 방문 통계 저장, 6시간마다 헤드리스 브라우저로 서비스 상태 점검·재기동",
      "품질 관리: 단위 테스트 56개 + 실제 API 답변 점검 18개 시나리오로 프롬프트 변경 때마다 회귀 확인",
      "Claude Code 바이브 코딩: 요구사항 정의 → AI 구현 → 검토·테스트 → PR 단위 반영"]),
    ("AI TOP 100 (2026) 예선 · 카카오톡 AI 상담 에이전트", "2026.10 (5시간 개인전)", "대회", "단독 수행",
     "Python, Claude API, Kakao Bot API, Docker, Caddy, AWS Lightsail",
     ["5시간 안에 카카오톡 채널에서 동작하는 AI 상담 에이전트를 설계·구현·배포",
      "프롬프트가 뚫려도 피해가 없도록 주문·취소 2단계 확인, 고객 키 서버 주입, 입력 검증, 호출 한도를 코드로 구현",
      "공격 시나리오 20개 레드팀 테스트 모두 방어, 예선 완주"]),
    ("온톨로지 기반 AI 에이전트 (FDE 강의 실습)", "2026", "강의 실습", "개인 실습",
     "TypeScript, Claude Agent SDK, PostgreSQL, Hono, React, Claude Code",
     ["제조 공정을 객체·관계·액션으로 모델링한 온톨로지(PostgreSQL 인스턴스·메타데이터 테이블)와 Hono API 구현",
      "액션 실행에 JSON Schema 검증·트랜잭션·감사 로그 적용",
      "Claude Agent SDK로 읽기 → 쓰기 → 제안 후 사람 승인(HITL) 에이전트 구현, 같은 구조를 보험 도메인으로 이전"]),
]

CSS = """
@page { size: A4; margin: 56pt 52pt 56pt 52pt; }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: "Nanum Myeongjo", serif; color: #000; font-size: 9.96pt; line-height: 1.6; }
h1 { font-family: "Nanum Gothic", sans-serif; font-weight: 800; font-size: 18pt; text-align: center; letter-spacing: 6pt; margin-bottom: 18pt; }
h2 { font-family: "Nanum Gothic", sans-serif; font-weight: 800; font-size: 10.5pt; margin: 20pt 0 6pt; break-after: avoid; page-break-after: avoid; }
section { break-inside: avoid; page-break-inside: avoid; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; border-top: 1.5pt solid #000; border-bottom: 1.5pt solid #000;
        break-inside: avoid; page-break-inside: avoid; }
table.split { break-inside: auto; page-break-inside: auto; }
table.split tr { break-inside: avoid; page-break-inside: avoid; }
table + table { margin-top: 24pt; }
td, th { border-top: 0.75pt solid #000; padding: 3pt 5pt; vertical-align: middle; font-size: 9.5pt; line-height: 15pt; }
tr:first-child td, tr:first-child th { border-top: 0; }
th, .head td { background: #e2e2e2; font-family: "Nanum Gothic", sans-serif; font-weight: 800; font-size: 9pt;
               -webkit-print-color-adjust: exact; print-color-adjust: exact; }
th { text-align: center; }
.head td { padding: 4pt 7pt; }
.label { text-align: center; font-family: "Nanum Gothic", sans-serif; font-weight: 800; font-size: 9pt; border-right: 0.75pt solid #000; }
td + td, th + th { border-left: 0.75pt solid #000; }
.label + td { border-left: 0; }
.title { font-family: "Nanum Gothic", sans-serif; font-weight: 800; font-size: 9pt; }
.c { text-align: center; }
.r { text-align: right; font-variant-numeric: tabular-nums; }
ul { list-style: none; padding: 1pt 0 1pt 4pt; }
li { line-height: 14.4pt; padding-left: 10pt; text-indent: -10pt; }
li::before { content: "- "; }
.blank { display: inline-block; min-width: 120pt; }
.note { font-size: 8.5pt; color: #333; margin-top: 4pt; }
.summary li { line-height: 16pt; }
.ax { break-before: page; page-break-before: always; }
.ax h2 { margin-top: 0; }
.ax table + table { margin-top: 14pt; }
.ax td { padding: 2pt 5pt; line-height: 13.5pt; }
.ax li { line-height: 13.5pt; }
"""


def page(title: str, body: str) -> str:
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{e(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Nanum+Gothic:wght@700;800&family=Nanum+Myeongjo:wght@400&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{body}</body></html>"""


COLS2 = '<colgroup><col style="width:92pt"><col></colgroup>'


def kv_table(rows, head=None, cols=COLS2) -> str:
    h = f'<tr class="head"><td colspan="2">{e(head)}</td></tr>' if head else ""
    return f'<table>{cols}{h}' + "".join(f'<tr><td class="label">{e(k)}</td><td>{v}</td></tr>' for k, v in rows) + "</table>"


def grid(headers, widths, rows, split=False) -> str:
    cols = "".join(f'<col style="width:{w}">' for w in widths)
    th = "".join(f"<th>{e(h)}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td{(' class=' + chr(34) + cls + chr(34)) if cls else ''}>{v}</td>" for v, cls in r) + "</tr>" for r in rows)
    return f'<table class="{"split" if split else ""}"><colgroup>{cols}</colgroup><tr>{th}</tr>{trs}</table>'


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


# ---------- 1. 이력서 (사용자가 준 이력서 디자인: 사진 + 번호 붙은 섹션) ----------
RESUME_CSS = """
@page { size: A4; margin: 28pt 0 30pt; }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: "Noto Sans KR", sans-serif; color: #111; font-size: 9.5pt; line-height: 1.5; }
.sheet { padding: 0 30pt; }
.top { border-top: 2.6pt solid #000; padding: 26pt 22pt 22pt; display: flex; gap: 60pt; align-items: center; border-bottom: 0.75pt solid #000; }
.photo { width: 87pt; height: 117pt; object-fit: cover; flex: none; margin-left: 10pt; }
.name { font-size: 28pt; font-weight: 700; letter-spacing: 3pt; margin-bottom: 10pt; }
.info { display: grid; grid-template-columns: 120pt auto; row-gap: 5pt; font-size: 10pt; }
.info dt { font-weight: 500; }
.info dd { font-weight: 400; color: #222; }
section { break-inside: avoid; page-break-inside: avoid; }
section.split { break-inside: auto; page-break-inside: auto; }
.sec-h { break-after: avoid; page-break-after: avoid; }
.str { break-inside: avoid; page-break-inside: avoid; }
.sec-h { display: flex; align-items: baseline; gap: 12pt; padding: 10pt 18pt 8pt; border-bottom: 0.75pt solid #999; }
.sec-h b { font-size: 13pt; font-weight: 700; }
.sec-h .no { font-weight: 500; margin-right: -6pt; }
.sec-h .en { font-size: 8pt; color: #888; letter-spacing: 0.4pt; }
.sec-h .aside { margin-left: auto; font-size: 8.5pt; color: #555; }
.rows { padding: 8pt 24pt 10pt; border-bottom: 0.75pt solid #000; }
.row { display: grid; grid-template-columns: 136pt 124pt 1fr; padding: 2.5pt 0; }
.row > :first-child { font-weight: 500; }
.rows.dotted { padding-top: 0; padding-bottom: 0; }
.rows.dotted .row { padding: 9pt 0; align-items: center; }
.rows.dotted .row + .row { border-top: 0.6pt dotted #888; }
.str { display: grid; grid-template-columns: 136pt 1fr; padding: 7pt 0; }
.str + .str { border-top: 0.6pt dotted #888; }
.str > b { font-weight: 500; }
.str ul { list-style: none; }
.str li { padding-left: 9pt; text-indent: -9pt; line-height: 14pt; color: #222; }
.str li::before { content: "· "; }
.skills { display: grid; grid-template-columns: repeat(4, auto); justify-content: start; column-gap: 40pt; row-gap: 2pt; padding: 8pt 24pt 10pt; }
"""

STRENGTHS = [
    ("Java · Spring", [
        f"Java·Spring 기반 실무 {TOTAL} (병무청·K-water·국가정보자원관리원 등 공공기관 사업 포함)",
        "Spring Boot 신규 설계·구축(LMS, 2인 팀에서 주도), Legacy Spring → Spring Boot 전환, C 배치 → Spring Batch 전환",
        "Oracle SQL 분석·튜닝, PL/SQL, MyBatis",
    ]),
    ("LLM 바이브 코딩", [
        "Claude Code로 AI 챗봇 서비스를 기획부터 배포·운영까지 직접 수행 (요구사항 정의 → AI 구현 → 검토·테스트 → PR 반영)",
        "프로젝트 스킬·테스트 자동화를 설정해 AI가 만든 코드를 검증하는 방식으로 작업",
    ]),
    ("AX · AI 서비스", [
        "AI 챗봇(Claude API·Tool Use·프롬프트 캐싱) 개발 후 실제 운영 중: 접근 제어, 비용 한도, 프롬프트 인젝션 방어, 운영 자동화",
        "AI TOP 100 (2026) 예선: 카카오톡 AI 상담 에이전트 5시간 개발·배포, 공격 시나리오 20/20 방어",
        "온톨로지 기반 AI 에이전트(사람 승인 흐름), GraphRAG(Neo4j) 강의 수료 후 실습",
    ]),
    ("운영", [
        "정관장 POS 유지보수, 클라이언트 프로그램 개선, Red Hat 서버 IDC 입고·설치·네트워크 설정, 장애 분석",
        "국가정보자원관리원 클라우드 운영 예방점검 자동화 (국가정보자원관리원장 표창)",
        "Docker·Jenkins·GitHub Actions 배포 자동화, Nginx·MariaDB 복제 기반 운영 환경 구성",
    ]),
]


def resume() -> str:
    import base64
    photo = HERE / "photo.png"
    img = (f'<img class="photo" src="data:image/png;base64,{base64.b64encode(photo.read_bytes()).decode()}" alt="">'
           if photo.exists() else '<div class="photo"></div>')

    def sec(no, title, en, inner, cls="rows", aside="", split=False):
        a = f'<span class="aside">{e(aside)}</span>' if aside else ""
        return (f'<section{' class="split"' if split else ''}><div class="sec-h"><span class="no">{no}.</span><b>{e(title)}</b><span class="en">{en}</span>{a}</div>'
                f'<div class="{cls}">{inner}</div></section>')

    def rows(items):
        return "".join("<div class=\"row\">" + "".join(f"<span>{x}</span>" for x in r) + "</div>" for r in items)

    head = (f'<div class="top">{img}<div><div class="name">김진용</div><dl class="info">'
            f'<dt>이메일</dt><dd>{e(D["contact"]["email"])}</dd>'
            f'<dt>연락처</dt><dd>{blank("phone")}</dd>'
            f'<dt>주소</dt><dd>{blank("address")}</dd>'
            f'<dt>생년월일</dt><dd>{blank("birth")}</dd></dl></div></div>')
    edu = rows([("배재 대학교 석사", "2025년 02월 졸업", "스마트ICT융합학과"),
                ("한국기술교육 대학교 학사", "2019년 08월 졸업", "메카트로닉스 공학부(생산시스템 학과)")])
    exp = rows([("에니아소프트", "2025년 6월 ~ 현재", "병무청 디지털 플랫폼 개발"),
                ("에이치에스 컴퍼니", "2023년 2월 ~ 2025년 5월", "사내 LMS 개발, 클라이언트 유지보수, 기업 홈페이지 개발"),
                ("님버스테크", "2022년 3월 ~ 2023년 2월", "Brity RPA 활용 자동화 프로그램 개발<br>클라우드 운영 예방점검 자동화 개발"),
                ("대신네트웍스", "2021년 12월 ~ 2022년 2월", "정관장 POS 시스템 유지보수"),
                ("삼양데이타시스템", "2021년 3월 ~ 2021년 12월", "K-water 업무시스템 통합 구축 사업")])
    strengths = "".join(f'<div class="str"><b>{e(t)}</b>{ul(b)}</div>' for t, b in STRENGTHS)
    certs = rows([("DAsP", "2021년 1월", "준전문가"), ("정보처리기사", "2020년 11월", "기사"), ("6시그마", "2016년 10월", "Green Belt")])
    acts = rows([("포트폴리오 AI 챗봇", "2026년 11월 ~ 운영 중", "Claude API 기반 경력 Q&amp;A 챗봇 개발·운영"),
                 ("AI TOP 100 예선 참가", "2026년 10월", "카카오톡 챗봇 상담 에이전트 개발(with claude)"),
                 ("표창장", "2022년 12월", "국가정보자원관리원장 표창"),
                 ("개발자 양성과정", "2020년 6월 ~ 2021년 2월", "대덕인재개발원")])
    skills = "".join(f"<span>{e(s)}</span>" for s in [
        "Java", "Docker", "Spring Security · JWT", "Linux",
        "Spring Boot", "Git", "Jenkins · GitHub Actions(CI/CD)", "Claude Code",
        "Oracle", "SQL 튜닝", "Nginx", ""])
    body = (head
            + sec(1, "학력 사항", "EDUCATION", edu)
            + sec(2, "경력 사항", "EXPERIENCE", exp, "rows dotted", f"총 {TOTAL} ({AS_OF[0]}년 {AS_OF[1]}월 기준)")
            + sec(3, "핵심 역량", "KEY STRENGTHS", strengths, split=True)
            + sec(4, "자격 사항", "CERTIFICATES", certs)
            + sec(5, "수상 및 활동", "AWARDS &amp; ACTIVITIES", acts)
            + sec(6, "핵심 스킬", "CORE SKILLS", skills, "skills"))
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>김진용 이력서</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<style>{RESUME_CSS}</style></head><body><div class="sheet">{body}</div></body></html>"""


# ---------- 2. 기술경력서 ----------
def project_table(title, period, client, company, role, env, duties) -> str:
    return (f'<table>{COLS2}<tr class="head"><td colspan="2">▣ {e(title)}</td></tr>'
            f'<tr><td class="label">기간</td><td>{e(period)}</td></tr>'
            f'<tr><td class="label">발주처 / 근무회사</td><td>{e(client)} / {e(company)}</td></tr>'
            f'<tr><td class="label">역할</td><td>{e(role)}</td></tr>'
            f'<tr><td class="label">개발환경</td><td>{e(env)}</td></tr>'
            f'<tr><td class="label">담당업무</td><td>{ul(duties)}</td></tr></table>')


def career() -> str:
    body = ["<h1>기 술 경 력 서</h1>"]
    body.append(kv_table([("성명", "김진용"), ("총 경력", f"{TOTAL} ({AS_OF[0]}.{AS_OF[1]:02d} 기준)")]))
    body.append("<h2>▣ 프로그래밍 기술</h2>")
    body.append(kv_table([(k, e(v)) for k, v in CAREER["skills"]] + [("LLM 활용", "Claude Code (바이브 코딩), Claude API · Claude Agent SDK")]))
    body.append("<h2>▣ 수행 프로젝트 (최근 순)</h2>")
    for no, name, period, env, duties in WORK:
        client, company, role = META[no]
        body.append(project_table(name, period_label(period), client, company, role, env, duties))
    # AX 프로젝트는 새 쪽에서 시작해 한 쪽에 모두 담는다
    body.append('<div class="ax"><h2>▣ AX 관련 프로젝트 (개인 · 대회 · 강의 실습)</h2>')
    for name, period, kind, role, env, duties in AX:
        body.append(project_table(name, period, kind, "개인", role, env, duties))
    body.append("</div>")
    return page("김진용 기술경력서", "".join(body))


# ---------- 3. 스킬인벤토리 ----------
def p(no):
    return next(x for x in WORK if x[0] == no)


SHORT = {8: "병무청", 7: "LMS", 6: "홈페이지", 5: "국정자원", 4: "DB손보", 3: "정관장", 2: "K-water"}
# (구분, 기술, 숙련도, 쓴 회사 프로젝트 번호, 비고) — 숙련도는 data.json skillNotes 의 '수준'을 따른다
SKILLS = [
    ("언어", "Java", "상", [8, 7, 6, 5, 3, 2], "신규 설계·구축, 레거시 전환, 배치 개발"),
    ("언어", "JavaScript / TypeScript", "중", [7, 6, 4], "React 프론트엔드, Brity RPA 스크립트. TypeScript는 강의 실습"),
    ("언어", "Python", "중", [], "실무 미사용. AI 챗봇·대회 에이전트·GraphRAG를 Python으로 개발"),
    ("언어", "SQL / PL/SQL", "상", [8, 3, 2], "복잡한 업무 쿼리, 실행계획 기반 튜닝, 프로시저·패키지"),
    ("프레임워크", "Spring Boot", "상", [8, 7, 6], "LMS 설계·구축 주도(2인 팀), Legacy Spring → Spring Boot 전환"),
    ("프레임워크", "Spring / eGovFramework", "중", [5, 3, 2], "공공 업무시스템 개발·유지보수"),
    ("프레임워크", "Spring Security · JWT · OAuth2.0", "상", [7], "인증·인가 구조 설계, 토큰 재발급, 소셜 로그인"),
    ("프레임워크", "Spring Batch", "중", [8], "C 배치를 Job·Step 기반 배치로 전환"),
    ("프레임워크", "MyBatis / iBatis", "상", [8, 7, 6, 5, 3, 2], ""),
    ("프레임워크", "React", "상", [7, 6], "React 18 + Vite 프론트엔드 직접 구축"),
    ("UI 도구", "Nexacro / WebSquare / OzReport", "중", [8, 2], "신규 화면 개발과 기존 화면 수정"),
    ("DBMS", "Oracle", "상", [8, 3, 2], "SQL 튜닝, 데이터 마이그레이션·정합성 검증"),
    ("DBMS", "MariaDB", "상", [7, 6], "DB 설계, 복제(Replication) 고가용성 구성"),
    ("DBMS", "PostgreSQL", "중", [5], "운영 자동화 DB 설계·개발"),
    ("배포·운영", "Docker", "상", [7, 6], "Dockerfile·docker-compose 작성, 배포 자동화"),
    ("배포·운영", "Jenkins", "상", [7], "서버 설치부터 빌드·배포 파이프라인 구성"),
    ("배포·운영", "GitHub Actions", "상", [7, 6], "빌드·테스트·배포 워크플로 직접 작성"),
    ("배포·운영", "Nginx", "상", [7, 6], "리버스 프록시, 로드밸런싱, SSL, RTMP 스트리밍"),
    ("배포·운영", "Linux (Red Hat, CentOS, Ubuntu)", "상", [7], "IDC 서버 입고·설치, 네트워크 설정, 셸 스크립트, 장애 분석"),
    ("배포·운영", "Ansible", "중", [5], "점검 Playbook 작성, 포털 연동 자동 실행"),
    ("배포·운영", "WAS (Tomcat, JBoss, Jeus)", "하", [8, 5, 3, 2], "개발·배포 환경으로 사용"),
    ("배포·운영", "Kubernetes", "하", [8], "kubectl로 구성·정보 조회 수준"),
    ("배포·운영", "AWS", "하", [], "실무 미사용. 대회에서 Lightsail에 Docker로 배포"),
    ("AI · LLM", "Claude Code (바이브 코딩)", "상", [], "실무 미사용. 개인 프로젝트에서 일상적으로 사용"),
    ("AI · LLM", "Claude API (Tool Use, 프롬프트 캐싱)", "중", [], "실무 미사용. 운영 중인 AI 챗봇, 대회 에이전트"),
    ("AI · LLM", "Claude Agent SDK", "하", [], "강의 실습 (사람 승인 흐름 에이전트)"),
    ("AI · LLM", "Neo4j · LangGraph (GraphRAG)", "하", [], "강의 수료 후 연습"),
    ("기타", "Brity RPA", "중", [4], "업무 자동화 프로그램 개발"),
    ("협업", "Git / GitHub, SVN, Redmine", "상", [8, 7, 6, 5, 3, 2], ""),
]


def inventory() -> str:
    body = ["<h1>스 킬 인 벤 토 리</h1>"]
    body.append(kv_table([("성명", "김진용"), ("총 경력", f"{TOTAL} ({AS_OF[0]}.{AS_OF[1]:02d} 기준)")]))
    body.append('<p class="note">숙련도 — 상: 설계·구축을 직접 함 / 중: 기능 개발·수정을 함 / 하: 사용·조회 수준.'
                "</p>")
    rows = []
    for cat, name, lv, nos, note in SKILLS:
        used = ", ".join(SHORT[n] for n in nos)
        rows.append([(e(cat), "c"), (e(name), ""), (lv, "c"), (e(used or "개인·대회 프로젝트"), ""), (e(note), "")])
    body.append('<h2>▣ 보유 기술</h2>')
    body.append(grid(["구분", "기술", "숙련도", "사용 프로젝트", "비고"],
                     ["60pt", "116pt", "40pt", "124pt", None], rows, split=True))
    return page("김진용 스킬인벤토리", "".join(body))


for name, fn in (("1_이력서", resume), ("2_기술경력서", career), ("3_스킬인벤토리", inventory)):
    (OUT / f"김진용_{name}.html").write_text(fn(), encoding="utf-8")
print("ok", TOTAL)
