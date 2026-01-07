import os

def build_prompt() -> str:
    email = os.getenv("PERSO_EMAIL")
    password = os.getenv("PERSO_PASSWORD")
    if not email or not password:
        raise ValueError("PERSO_EMAIL / PERSO_PASSWORD 환경변수가 필요합니다.")

    return f"""
다음 작업을 수행하세요. 각 단계마다 반드시 screenshot을 찍고, 화면에서 결과를 확인한 뒤 다음 단계로 진행하세요.

목표: Perso.ai에 로그인하고 성공 여부를 확인하세요.

1) bash로 Firefox 실행
- (DISPLAY=:1 /usr/local/bin/firefox --no-remote --new-instance about:blank >/tmp/firefox.log 2>&1 &)
- 2초 wait 후 screenshot
- 만약 창이 안 뜨면: bash로 "tail -n 80 /tmp/firefox.log" 실행 후 그 결과를 보고 판단, 그리고 screenshot

2) https://perso.ai/ko/login 접속
- 주소창 클릭 → URL 입력 → Enter
- 로딩 후 screenshot

3) 이메일 입력: {email}
- 이메일 입력칸 클릭 → 입력
- '계속' 버튼 클릭
- 다음 화면으로 넘어갔는지 screenshot

4) 비밀번호 입력: {password}
- 비밀번호 입력칸 클릭 → 입력
- '로그인' 버튼 클릭
- 로그인 성공/실패를 화면에서 확인하고 screenshot

주의:
- 입력이 안 되면 먼저 해당 입력칸을 다시 클릭하고, 전체 선택(Ctrl+A) 후 다시 입력하세요.
- 화면에 에러 문구가 보이면 반드시 screenshot을 남기고, 보이는 에러 문구를 요약하세요.
""".strip()