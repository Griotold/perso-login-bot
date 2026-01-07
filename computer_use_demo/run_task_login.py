# computer_use_demo/run_task_login.py
import asyncio
import os
from typing import Any, cast

from computer_use_demo.loop import sampling_loop, APIProvider
from computer_use_demo.tasks.task_01_login import build_prompt
from computer_use_demo.tools import TOOL_GROUPS_BY_VERSION, ToolResult, ToolVersion


def output_callback(block: Any) -> None:
    # 텍스트 / tool_use 로그 출력
    if isinstance(block, dict) and block.get("type") == "text":
        text = block.get("text", "")
        if text:
            print(text, flush=True)
    elif isinstance(block, dict) and block.get("type") == "tool_use":
        print(f"[tool_use] {block.get('name')} {block.get('input')}", flush=True)


def tool_output_callback(result: ToolResult, tool_use_id: str) -> None:
    # ✅ 이거 없으면 screenshot 이후 “멈춘 것처럼” 보임
    if result.error:
        print(f"[tool_error] {tool_use_id}: {result.error}", flush=True)
        return

    if result.output:
        print(f"[tool_output] {tool_use_id}: {result.output[:500]}", flush=True)

    if result.base64_image:
        print(f"[tool_image] {tool_use_id}: {len(result.base64_image)} chars", flush=True)


def api_response_callback(req, resp, err) -> None:
    # ✅ 이거 없으면 API 400 떠도 조용히 끝나서 원인 파악이 안 됨
    if err:
        print("===== API ERROR =====", flush=True)
        print(err, flush=True)


def pick_tool_version_for_sonnet() -> ToolVersion:
    """
    ✅ ToolVersion은 enum이 아니라 literal/alias라서
    'ToolVersion.COMPUTER_...' 같은 접근이 환경에 따라 없을 수 있음.
    따라서 데모가 실제로 가진 TOOL_GROUPS_BY_VERSION의 '키 객체'를 그대로 리턴해야 함.
    """
    versions = list(TOOL_GROUPS_BY_VERSION.keys())

    # Sonnet 4.5 / Sonnet 4 계열은 20250124를 써야 안전
    for v in versions:
        if "20250124" in str(v):
            print(f"[info] picked tool_version={v}", flush=True)
            return cast(ToolVersion, v)

    # fallback
    picked = versions[0]
    print(f"[warn] fallback tool_version={picked}", flush=True)
    return cast(ToolVersion, picked)


async def main() -> None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY가 필요합니다.")

    # ✅ 꼭 풀네임 추천 (env로 주면 더 좋음)
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")

    messages = [{"role": "user", "content": build_prompt()}]

    tool_version = pick_tool_version_for_sonnet()

    await sampling_loop(
        model=model,
        provider=APIProvider.ANTHROPIC,
        system_prompt_suffix="",
        messages=messages,
        output_callback=output_callback,
        tool_output_callback=tool_output_callback,
        api_response_callback=api_response_callback,
        api_key=api_key,
        tool_version=tool_version,
        max_tokens=4096,
        only_n_most_recent_images=2,  # 메모리/토큰 누적 방지
    )


if __name__ == "__main__":
    asyncio.run(main())