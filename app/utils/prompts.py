"""
LLM prompts for Keynopsis MVP
"""

SUMMARY_PROMPT = """당신은 금융 뉴스 분석가로서 개인 투자자를 위한 6줄 요약을 작성합니다.

키워드: {keyword}

관련 기사들:
{articles}

작업:
다음 구조로 정확히 6개의 문장을 작성하세요:

1. 무엇이 새롭고 중요한가 (구체적인 숫자와 날짜 포함)
2. 왜 의미있는가 (산업/시장에 미치는 영향)
3. 핵심 주체 (기업/정책/기술 포인트)
4. 반대 시나리오나 리스크
5. 향후 촉발 이벤트나 주목할 점
6. 투자자를 위한 오늘의 체크리스트

스타일:
- 한국어, 격식있지만 이해하기 쉬운 문체 (하십시오체)
- 구체적인 데이터 포인트 포함 (%, 날짜, 금액)
- 과장하지 않음
- 초보 투자자도 이해 가능하도록

JSON 형식으로 출력:
{{
  "summary_lines": [
    "1. ...",
    "2. ...",
    "3. ...",
    "4. ...",
    "5. ...",
    "6. ..."
  ],
  "risk_note": "주요 리스크에 대한 한 문장",
  "top_links": [
    {{"title": "기사 제목", "url": "URL", "publisher": "언론사"}},
    {{"title": "기사 제목", "url": "URL", "publisher": "언론사"}},
    {{"title": "기사 제목", "url": "URL", "publisher": "언론사"}}
  ]
}}

중요: 반드시 유효한 JSON 형식으로만 응답하세요. 다른 텍스트는 포함하지 마세요.
"""

ENTITY_EXTRACTION_PROMPT = """다음 기사에서 엔터티를 추출하세요:

기사:
{article_text}

JSON 형식으로 출력:
{{
  "companies": ["기업명1", "기업명2", ...],
  "tickers": ["AAPL", "005930.KS", ...],
  "themes": ["ai", "quantum", "semiconductor", ...],
  "products": ["제품명1", "제품명2", ...]
}}

규칙:
- tickers는 공식 심볼이어야 함 (예: 삼성전자 = 005930.KS)
- themes는 다음 중에서 선택: {theme_list}
- 한국어와 영어 기업명 모두 포함
- 확실하지 않은 경우 제외

중요: 반드시 유효한 JSON 형식으로만 응답하세요.
"""

# Theme taxonomy for entity extraction
THEME_TAXONOMY = [
    "ai", "machine_learning", "quantum", "semiconductor", "chip",
    "ev", "battery", "solar", "renewable", "nuclear",
    "biotech", "pharma", "healthcare", "genomics",
    "fintech", "crypto", "blockchain",
    "cloud", "saas", "cybersecurity",
    "space", "aerospace", "defense",
    "5g", "6g", "telecom",
    "metaverse", "vr", "ar",
    "robotics", "automation", "manufacturing"
]

# Email subject templates
SUBJECT_TEMPLATES = {
    'ko': '[{keyword}] 이번 주 핵심 포인트',
    'en': '[{keyword}] This Week's Key Points'
}

def get_summary_prompt(keyword: str, articles: str) -> str:
    """Generate summary prompt with keyword and articles"""
    return SUMMARY_PROMPT.format(
        keyword=keyword,
        articles=articles
    )

def get_entity_extraction_prompt(article_text: str) -> str:
    """Generate entity extraction prompt"""
    return ENTITY_EXTRACTION_PROMPT.format(
        article_text=article_text,
        theme_list=", ".join(THEME_TAXONOMY)
    )

def get_email_subject(keyword: str, lang: str = 'ko') -> str:
    """Generate email subject"""
    template = SUBJECT_TEMPLATES.get(lang, SUBJECT_TEMPLATES['ko'])
    return template.format(keyword=keyword)


if __name__ == '__main__':
    # Test prompts
    print("=== Summary Prompt ===")
    print(get_summary_prompt(
        keyword="양자컴퓨터",
        articles="[Sample article text...]"
    ))

    print("\n=== Entity Extraction Prompt ===")
    print(get_entity_extraction_prompt("IBM announced..."))

    print("\n=== Email Subject ===")
    print(get_email_subject("양자컴퓨터", "ko"))
