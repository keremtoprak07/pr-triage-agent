"""
tests/test_safety_hooks.py — agent/safety_hooks.py için birim testleri.

bash_safety_hook'un:
  • rm -rf, curl, pip install gibi tehlikeli komutları engellediğini (decision=block),
  • pytest, git status, git diff komutlarına izin verdiğini (boş dict)
doğrular.
"""

from __future__ import annotations

import pytest
from agent.safety_hooks import bash_safety_hook, _is_allowed


# ── _is_allowed yardımcı fonksiyonu ───────────────────────────────────────────

class TestIsAllowed:
    # İzin verilen komutlar
    def test_pytest_bare(self):
        assert _is_allowed("pytest") is True

    def test_pytest_with_path(self):
        assert _is_allowed("pytest sandbox_repo") is True

    def test_pytest_with_flags(self):
        assert _is_allowed("pytest -v --tb=short sandbox_repo/") is True

    def test_git_status_bare(self):
        assert _is_allowed("git status") is True

    def test_git_status_with_flag(self):
        assert _is_allowed("git status --short") is True

    def test_git_diff_bare(self):
        assert _is_allowed("git diff") is True

    def test_git_diff_with_path(self):
        assert _is_allowed("git diff sandbox_repo/pricing.py") is True

    def test_leading_whitespace_allowed(self):
        assert _is_allowed("  pytest sandbox_repo") is True

    # Engellenen komutlar
    def test_rm_rf(self):
        assert _is_allowed("rm -rf /") is False

    def test_curl(self):
        assert _is_allowed("curl https://example.com") is False

    def test_pip_install(self):
        assert _is_allowed("pip install requests") is False

    def test_git_push(self):
        assert _is_allowed("git push origin main") is False

    def test_git_commit(self):
        assert _is_allowed("git commit -m 'msg'") is False

    def test_shell_injection(self):
        assert _is_allowed("pytest; rm -rf .") is False

    def test_empty_string(self):
        assert _is_allowed("") is False

    def test_python_exec(self):
        assert _is_allowed("python -c 'import os; os.system(\"rm -rf /\")'") is False


# ── bash_safety_hook async fonksiyonu ─────────────────────────────────────────

def _make_input(command: str) -> dict:
    return {"tool_input": {"command": command}}


DUMMY_TOOL_ID = "toolu_test_001"
DUMMY_CONTEXT = {"agent_id": "test-agent", "agent_type": "main"}


@pytest.mark.anyio
async def test_hook_allows_pytest():
    result = await bash_safety_hook(_make_input("pytest"), DUMMY_TOOL_ID, DUMMY_CONTEXT)
    assert result == {}


@pytest.mark.anyio
async def test_hook_allows_pytest_with_args():
    result = await bash_safety_hook(
        _make_input("pytest sandbox_repo -v"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result == {}


@pytest.mark.anyio
async def test_hook_allows_git_status():
    result = await bash_safety_hook(
        _make_input("git status"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result == {}


@pytest.mark.anyio
async def test_hook_allows_git_diff():
    result = await bash_safety_hook(
        _make_input("git diff sandbox_repo/pricing.py"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result == {}


@pytest.mark.anyio
async def test_hook_blocks_rm_rf():
    result = await bash_safety_hook(
        _make_input("rm -rf /"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result["decision"] == "block"
    assert "rm -rf /" in result["reason"]


@pytest.mark.anyio
async def test_hook_blocks_curl():
    result = await bash_safety_hook(
        _make_input("curl https://example.com"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result["decision"] == "block"
    assert "curl" in result["reason"]


@pytest.mark.anyio
async def test_hook_blocks_git_push():
    result = await bash_safety_hook(
        _make_input("git push origin main"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result["decision"] == "block"


@pytest.mark.anyio
async def test_hook_blocks_pip_install():
    result = await bash_safety_hook(
        _make_input("pip install requests"), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result["decision"] == "block"


@pytest.mark.anyio
async def test_hook_blocks_shell_injection():
    result = await bash_safety_hook(
        _make_input("pytest; rm -rf ."), DUMMY_TOOL_ID, DUMMY_CONTEXT
    )
    assert result["decision"] == "block"


@pytest.mark.anyio
async def test_hook_blocks_empty_command():
    result = await bash_safety_hook(_make_input(""), DUMMY_TOOL_ID, DUMMY_CONTEXT)
    assert result["decision"] == "block"


@pytest.mark.anyio
async def test_hook_missing_tool_input_key():
    """tool_input anahtarı eksikse boş komut gibi davranmalı (block)."""
    result = await bash_safety_hook({}, DUMMY_TOOL_ID, DUMMY_CONTEXT)
    assert result["decision"] == "block"
