"""프리랜서 제안용 이력서·기술경력서·스킬인벤토리 PDF 를 만든다.

    python3 tools/freelance/build.py          # tools/freelance/out/*.html 생성
    node tools/career_pdf/render.js ...       # 대신 아래 render.js 사용
    node tools/freelance/render.js            # out/*.pdf 생성

- 회사 프로젝트 내용은 tools/career_pdf/build.py(경력기술서 원문)를 그대로 가져온다.
- 개인 프로젝트·학력·자격은 data.json 에서 가져온다. 추측으로 채우지 않는다.
- 지원 분야와 생년월일·연락처·주소·병역 등은 저장소가 공개라서 private.json(커밋 안 함)에서만 읽는다.
  없으면 빈칸으로 둔다.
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
TARGET = P.get("target", "")  # 지원 분야 (예: 프로젝트명 · 역할). 공개 저장소라 private.json 에만 둔다
e = html.escape


def blank(key: str) -> str:
    v = P.get(key)
    return e(v) if v else '<span class="blank">&nbsp;</span>'


# ---------- 회사 프로젝트 (경력기술서 원문 + 발주처·근무회사·역할) ----------
META = {  # 프로젝트 번호 → (발주처, 근무회사, 역할)
    8: ("병무청", "에니아소프트", "개발 (레거시 전환·배치·SQL 튜닝)"),
    7: ("에이치에스 컴퍼니 (자사 서비스)", "에이치에스 컴퍼니", "단독 수행 (설계·개발·배포·운영)"),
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


def personal() -> str:
    return kv_table([
        ("성명", "김진용 (Jinyong Kim)"),
        ("생년월일", blank("birth")),
        ("연락처", blank("phone")),
        ("이메일", e(D["contact"]["email"])),
        ("주소", blank("address")),
        ("병역", blank("military")),
        ("지원 분야", e(TARGET)),
        ("투입 가능일", blank("available")),
        ("총 경력", f"{TOTAL} ({FIRST[0]}.{FIRST[1]:02d} ~ 현재, {AS_OF[0]}.{AS_OF[1]:02d} 기준)"),
        ("포트폴리오", f'{e(D["siteUrl"])}<br>GitHub: {e(D["contact"]["links"][0]["url"])}'),
    ], head="인적 사항")


# ---------- 1. 이력서 ----------
def resume() -> str:
    edu = [c for c in D["credentials"] if "학교" in c["title"]]
    certs = [c for c in D["credentials"] if c["title"] in ("DAsP", "정보처리기사")]
    awards = [c for c in D["credentials"] if "표창" in c["title"]]
    exp = D["experience"]
    body = ["<h1>이 력 서</h1>", personal()]
    body.append("<h2>▣ 지원 조건별 핵심 역량</h2>")
    body.append(grid(["요구 조건", "보유 역량"], ["118pt", None], [
        [("Java", "label"), (ul([
            f"Java·Spring 기반 실무 {TOTAL} (병무청·K-water·국가정보자원관리원 등 공공기관 사업 포함)",
            "Spring Boot 신규 설계·구축(LMS 단독), Legacy Spring → Spring Boot 전환, C 배치 → Spring Batch 전환",
            "Oracle SQL 분석·튜닝, PL/SQL, MyBatis",
        ]), "")],
        [("LLM 바이브 코딩", "label"), (ul([
            "Claude Code로 AI 챗봇 서비스를 기획부터 배포·운영까지 직접 수행 (요구사항 정의 → AI 구현 → 검토·테스트 → PR 반영)",
            "프로젝트 스킬·테스트 자동화를 설정해 AI가 만든 코드를 검증하는 방식으로 작업",
        ]), "")],
        [("AX 프로젝트 (우대)", "label"), (ul([
            "AI 챗봇(Claude API·Tool Use·프롬프트 캐싱) 개발 후 실제 운영 중: 접근 제어, 비용 한도, 인젝션 방어, 운영 자동화",
            "AI TOP 100 (2026) 예선: 카카오톡 AI 상담 에이전트 5시간 개발·배포, 공격 시나리오 20/20 방어",
            "온톨로지 기반 AI 에이전트(사람 승인 흐름) 강의 실습",
        ]), "")],
        [("운영", "label"), (ul([
            "정관장 POS 유지보수, 클라이언트 프로그램 개선, Red Hat 서버 초기 세팅·장애 분석",
            "국가정보자원관리원 클라우드 운영 예방점검 자동화 (국가정보자원관리원장 표창)",
            "Docker·Jenkins·GitHub Actions 배포 자동화, Nginx·MariaDB 복제 기반 운영 환경 구성",
        ]), "")],
    ]))
    body.append("<section><h2>▣ 경력 사항</h2>")
    body.append(grid(["기간", "회사", "주요 업무"], ["110pt", "110pt", None],
                     [[(e(x["period"].replace(" — ", " ~ ").replace("현재", "현재")), "c"), (e(x["title"]), "c"), (e(x["desc"]), "")] for x in exp]) + "</section>")
    body.append("<h2>▣ 학력 · 자격 · 수상</h2>")
    rows = [[(c["year"], "c"), ("학력", "c"), (e(c["title"] + " " + c["desc"]), "")] for c in edu]
    rows += [[(c["year"], "c"), ("자격", "c"), (e(c["title"] + (f" ({c['desc']})" if c["desc"] else "")), "")] for c in certs]
    rows += [[(c["year"], "c"), ("수상", "c"), (e(c["title"] + f" ({c['desc']})"), "")] for c in awards]
    rows.sort(key=lambda r: r[0][0], reverse=True)
    body.append(grid(["연도", "구분", "내용"], ["60pt", "60pt", None], rows))
    body.append("<h2>▣ 교육 · 학습</h2>")
    body.append(grid(["구분", "내용"], ["118pt", None], [
        [("개발자 양성과정", "label"), ("대덕인재개발원 (2020.12 ~ 2021.02) · 팀 프로젝트: 헬스케어 머천다이징 솔루션 (egovFramework, Oracle)", "")],
        [("GraphRAG", "label"), (e("Neo4j 지식그래프 · GraphRAG 강의 수료 후 혼자 연습 중 (벡터 검색, Text2Cypher, LangGraph 에이전트, RAGAS 평가)"), "")],
        [("FDE · AI 에이전트", "label"), (e("온톨로지 기반 AI 에이전트 강의 수료 후 혼자 연습 중 (Claude Agent SDK, 사람 승인 흐름)"), "")],
    ]))
    return page("김진용 이력서", "".join(body))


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
    body.append(kv_table([("성명", "김진용"), ("지원 분야", e(TARGET)), ("총 경력", f"{TOTAL} ({AS_OF[0]}.{AS_OF[1]:02d} 기준)")]))
    body.append("<h2>▣ 프로그래밍 기술</h2>")
    body.append(kv_table([(k, e(v)) for k, v in CAREER["skills"]] + [("LLM 활용", "Claude Code (바이브 코딩), Claude API · Claude Agent SDK")]))
    body.append("<h2>▣ 수행 프로젝트 (최근 순)</h2>")
    for no, name, period, env, duties in WORK:
        client, company, role = META[no]
        body.append(project_table(name, period_label(period), client, company, role, env, duties))
    body.append("<h2>▣ AX 관련 프로젝트 (개인 · 대회 · 강의 실습)</h2>")
    for name, period, kind, role, env, duties in AX:
        body.append(project_table(name, period, kind, "개인", role, env, duties))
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
    ("프레임워크", "Spring Boot", "상", [8, 7, 6], "LMS 단독 구축, Legacy Spring → Spring Boot 전환"),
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
    ("배포·운영", "Linux (Red Hat, CentOS, Ubuntu)", "상", [7], "서버 세팅, 셸 스크립트, 로그 확인·장애 분석"),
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
    body.append(kv_table([("성명", "김진용"), ("지원 분야", e(TARGET)), ("총 경력", f"{TOTAL} ({AS_OF[0]}.{AS_OF[1]:02d} 기준)")]))
    body.append('<p class="note">숙련도 — 상: 설계·구축을 직접 함 / 중: 기능 개발·수정을 함 / 하: 사용·조회 수준.'
                " 실무 경력은 회사 프로젝트 기간을 월 단위로 합친 값(겹치는 달은 한 번만)이며, 개인·대회 프로젝트는 넣지 않았습니다.</p>")
    rows = []
    for cat, name, lv, nos, note in SKILLS:
        m = len(set().union(*(months(p(n)[2]) for n in nos))) if nos else 0
        used = ", ".join(SHORT[n] for n in nos)
        rows.append([(e(cat), "c"), (e(name), ""), (lv, "c"), (f"{m}개월" if m else "-", "r"), (e(used or "개인·대회 프로젝트"), ""), (e(note), "")])
    body.append('<h2>▣ 보유 기술</h2>')
    body.append(grid(["구분", "기술", "숙련도", "실무 경력", "사용 프로젝트", "비고"],
                     ["60pt", "104pt", "38pt", "52pt", "112pt", None], rows, split=True))
    return page("김진용 스킬인벤토리", "".join(body))


for name, fn in (("1_이력서", resume), ("2_기술경력서", career), ("3_스킬인벤토리", inventory)):
    (OUT / f"김진용_{name}.html").write_text(fn(), encoding="utf-8")
print("ok", TOTAL)
