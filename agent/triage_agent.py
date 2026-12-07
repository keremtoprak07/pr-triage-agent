"""
agent/triage_agent.py — PR & Kod-İnceleme Triage Ajanı

Kullanım:
    python -m agent.triage_agent --repo ./sandbox_repo --issue "pricing modülü testleri başarısız"
    triage --repo ./sandbox_repo --issue "pricing modülü testleri başarısız"
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

import anyio
from claude_agent_sdk import (
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    AssistantMessage,
    TextBlock,
    query,
)

from agent.safety_hooks import bash_safety_hook


SYSTEM_PROMPT = """\
Sen bir kıdemli yazılım mühendisisin. Görevin:
1. Verilen repo yolundaki kod tabanını incele.
2. Belirtilen issue/hata raporunu analiz et.
3. pytest çıktısını kontrol et (yalnızca `pytest` veya `git diff/status` çalıştırabilirsin).
4. Kök neden analizini yap ve hangi dosyaların değiştirilmesi gerektiğini belirt.
5. Önerilen düzeltmeleri açıkla — kodu düzeltme, yalnızca analiz ve öneri sun.

Yanıtını şu yapıda sun:
## Kök Neden Analizi
...
## Etkilenen Dosyalar
...
## Önerilen Düzeltmeler
...
"""


def build_prompt(repo: str, issue: str) -> str:
    return (
        f"Repo yolu: {repo}\n\n"
        f"Issue / hata raporu:\n{issue}\n\n"
        "Lütfen kök neden analizini yap ve etkilenen dosyaları özetle."
    )


async def run_triage(repo: str, issue: str) -> None:
    repo_path = Path(repo).resolve()
    if not repo_path.exists():
        print(f"Hata: repo yolu bulunamadı → {repo_path}", file=sys.stderr)
        sys.exit(1)

    prompt = build_prompt(str(repo_path), issue)

    options = ClaudeAgentOptions(
        cwd=str(repo_path),
        allowed_tools=["Read", "Glob", "Grep", "Edit", "Bash"],
        permission_mode="acceptEdits",
        system_prompt=SYSTEM_PROMPT,
        max_turns=20,
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="Bash", hooks=[bash_safety_hook])
            ]
        },
    )

    print(f"\n{'='*60}")
    print(f"PR Triage Ajanı başlatılıyor…")
    print(f"  Repo : {repo_path}")
    print(f"  Issue: {issue}")
    print(f"{'='*60}\n")

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock) and block.text.strip():
                    print(block.text, flush=True)
        elif isinstance(message, ResultMessage):
            print(f"\n{'='*60}")
            print("Triage tamamlandı.")
            print(f"Stop reason: {message.stop_reason}")
            print(f"{'='*60}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="PR & Kod-İnceleme Triage Ajanı",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Örnek:\n"
            "  python -m agent.triage_agent \\\n"
            "    --repo ./sandbox_repo \\\n"
            '    --issue "pricing modülündeki testler başarısız, indirim hesabı yanlış"\n'
        ),
    )
    parser.add_argument(
        "--repo",
        required=True,
        help="İncelenecek repo'nun yolu (örn. ./sandbox_repo)",
    )
    parser.add_argument(
        "--issue",
        required=True,
        help="Issue açıklaması veya hata raporu",
    )
    args = parser.parse_args()

    anyio.run(run_triage, args.repo, args.issue)


if __name__ == "__main__":
    main()
