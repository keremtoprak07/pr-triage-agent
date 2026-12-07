"""
agent/safety_hooks.py — Bash aracını kısıtlayan PreToolUse hook.

İzin verilen komutlar:
  • pytest  (herhangi bir argümanla)
  • git status
  • git diff  (herhangi bir argümanla)

Diğer tüm shell komutları engellenip hata döndürülür.
"""

from __future__ import annotations

import re
from typing import Any

# İzin verilen komut kalıpları (tam satır eşleşmesi)
_ALLOWED_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^\s*pytest(\s+.*)?$"),
    re.compile(r"^\s*git\s+status(\s+.*)?$"),
    re.compile(r"^\s*git\s+diff(\s+.*)?$"),
]


def _is_allowed(command: str) -> bool:
    """Komutun izin verilen kalıplardan biriyle eşleşip eşleşmediğini kontrol eder."""
    return any(pat.match(command) for pat in _ALLOWED_PATTERNS)


async def bash_safety_hook(
    input_data: dict[str, Any],
    tool_use_id: str,
    context: dict[str, Any],
) -> dict[str, Any]:
    """PreToolUse hook: yalnızca pytest ve git status/diff komutlarına izin verir.

    Args:
        input_data: Araç girdisi; ``tool_input.command`` Bash komutunu içerir.
        tool_use_id: Araç çağrısı kimliği (loglama için).
        context: Ajan bağlamı (agent_id, agent_type vb.).

    Returns:
        Boş dict → komutun çalışmasına izin verilir.
        ``{"decision": "block", "reason": ...}`` → komut engellenir.
    """
    tool_input: dict[str, Any] = input_data.get("tool_input", {})
    command: str = tool_input.get("command", "")

    if _is_allowed(command):
        return {}  # izin ver

    return {
        "decision": "block",
        "reason": (
            f"Güvenlik politikası: bu komuta izin verilmiyor → {command!r}. "
            "Yalnızca `pytest`, `git status` ve `git diff` komutları çalıştırılabilir."
        ),
    }
