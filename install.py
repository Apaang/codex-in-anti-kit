#!/usr/bin/env python3
"""Cross-platform installer for codex-in-anti-kit (Antigravity + OpenAI Codex CLI)."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None  # type: ignore[assignment]

REPO_ROOT = Path(__file__).resolve().parent
PLUGIN_SRC = REPO_ROOT / "plugin" / "codex-in-anti"
FALLBACK_SKILL_SRC = REPO_ROOT / "skills" / "codex-worker"
WORKER_CONFIG_SRC = REPO_ROOT / "config" / "worker.config.toml"
GEMINI_RULES_SRC = REPO_ROOT / "config" / "GEMINI.codex-routing.md"

RULE_START = "<!-- codex-in-anti-kit:start -->"
RULE_END = "<!-- codex-in-anti-kit:end -->"


def _timestamp() -> str:
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def _backup_if_exists(path: Path, *, dry_run: bool) -> Path | None:
    if not path.is_file():
        return None
    backup = path.with_name(f"{path.name}.bak.{_timestamp()}")
    if not dry_run:
        shutil.copy2(path, backup)
    return backup


def _resolve_python(explicit_python: str | None) -> str:
    if explicit_python:
        candidate = Path(explicit_python).expanduser()
        if not candidate.is_file():
            raise FileNotFoundError(f"指定的 Python 可执行文件不存在: {candidate}")
        resolved = str(candidate.resolve())
    else:
        resolved = str(Path(sys.executable).resolve())

    if os.name == "nt" and "windowsapps" in resolved.lower():
        print(
            f"[警告] 当前 Python 路径位于 WindowsApps ({resolved})，"
            "可能是微软商店别名空壳，建议通过 --python 指定真实 python.exe 绝对路径。",
            file=sys.stderr,
        )

    check = subprocess.run(
        [resolved, "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=10,
    )
    if check.returncode != 0:
        raise RuntimeError(f"无法执行 Python ({resolved}): {check.stderr.strip()}")
    parts = check.stdout.strip().split(".")
    if len(parts) >= 2 and (int(parts[0]), int(parts[1])) < (3, 11):
        raise RuntimeError(
            f"Python 版本过低 ({check.stdout.strip()})。isolated 模式需要 Python 3.11+（内置 tomllib）。"
        )
    return resolved


def _copy_tree_clean(src: Path, dst: Path, *, dry_run: bool) -> None:
    if dry_run:
        print(f"[dry-run] 同步目录: {src} -> {dst}")
        return
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".git", ".DS_Store"),
    )


def _write_mcp_config(plugin_dst: Path, python_exe: str, *, dry_run: bool) -> Path:
    mcp_path = plugin_dst / "mcp_config.json"
    template_path = PLUGIN_SRC / "mcp_config.json"
    data = json.loads(template_path.read_text(encoding="utf-8"))
    data["mcpServers"]["codex_worker"]["command"] = python_exe
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if dry_run:
        print(f"[dry-run] 写入 MCP 配置: {mcp_path} (command={python_exe})")
        return mcp_path
    mcp_path.write_text(rendered, encoding="utf-8")
    return mcp_path


def _replace_toml_top_key(content: str, key: str, value: str) -> str:
    quoted = json.dumps(value, ensure_ascii=False)
    pattern = re.compile(rf"(?m)^{re.escape(key)}\s*=\s*.*$")
    if pattern.search(content):
        return pattern.sub(f"{key} = {quoted}", content, count=1)
    return f"{key} = {quoted}\n{content}"


def _install_worker_config(
    codex_home: Path,
    *,
    model: str | None,
    effort: str | None,
    service_tier: str | None,
    keep_existing: bool,
    dry_run: bool,
) -> tuple[Path, Path | None, bool]:
    dst = codex_home / "worker.config.toml"
    if dst.is_file() and keep_existing:
        return dst, None, False

    content = WORKER_CONFIG_SRC.read_text(encoding="utf-8")
    if model:
        content = _replace_toml_top_key(content, "model", model)
    if effort:
        content = _replace_toml_top_key(content, "model_reasoning_effort", effort)
    if service_tier:
        content = _replace_toml_top_key(content, "service_tier", service_tier)

    if tomllib is not None:
        tomllib.loads(content)

    backup = _backup_if_exists(dst, dry_run=dry_run)
    if dry_run:
        print(f"[dry-run] 写入 Worker 配置: {dst}")
        return dst, backup, True

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(content, encoding="utf-8")
    return dst, backup, True


def _merge_gemini_rules(gemini_home: Path, *, dry_run: bool) -> tuple[Path, Path | None, str]:
    dst = gemini_home / "GEMINI.md"
    snippet = GEMINI_RULES_SRC.read_text(encoding="utf-8").strip() + "\n"

    if not dst.is_file():
        if dry_run:
            print(f"[dry-run] 创建 GEMINI.md: {dst}")
            return dst, None, "created"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(snippet, encoding="utf-8")
        return dst, None, "created"

    existing = dst.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(RULE_START)}.*?{re.escape(RULE_END)}\r?\n?",
        re.DOTALL,
    )
    if pattern.search(existing):
        updated = pattern.sub(snippet, existing, count=1)
        action = "updated"
    else:
        sep = "\n\n" if existing and not existing.endswith("\n\n") else ("\n" if existing and not existing.endswith("\n") else "")
        updated = existing + sep + snippet
        action = "appended"

    backup = _backup_if_exists(dst, dry_run=dry_run)
    if dry_run:
        print(f"[dry-run] {action} GEMINI.md: {dst}")
        return dst, backup, action

    dst.write_text(updated, encoding="utf-8")
    return dst, backup, action


def _run_doctor(python_exe: str, plugin_dst: Path, codex_home: Path) -> int:
    doctor_script = plugin_dst / "server" / "codex_run.py"
    env = os.environ.copy()
    env["CODEX_HOME"] = str(codex_home)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    print("\n=== 运行环境体检 (codex_run.py doctor) ===")
    proc = subprocess.run(
        [python_exe, str(doctor_script), "doctor"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print(proc.stderr.strip(), file=sys.stderr)
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(
        description="安装 codex-in-anti-kit（Antigravity 插件 + MCP + Codex Worker 隔离配置 + 默认路由规则）"
    )
    parser.add_argument(
        "--gemini-home",
        default=str(Path.home() / ".gemini"),
        help="Antigravity / Gemini 配置根目录（默认: ~/.gemini）",
    )
    parser.add_argument(
        "--codex-home",
        default=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")),
        help="Codex 配置根目录（默认: $CODEX_HOME 或 ~/.codex）",
    )
    parser.add_argument(
        "--python",
        dest="python_exe",
        default=None,
        help="写入 mcp_config.json 的 Python 3.11+ 可执行文件路径（默认自动使用当前运行脚本的 Python）",
    )
    parser.add_argument("--model", default=None, help="覆写 worker.config.toml 中的默认模型（例如 gpt-6.2-sol）")
    parser.add_argument("--effort", default=None, help="覆写思考深度（例如 low / medium / high / xhigh）")
    parser.add_argument(
        "--service-tier",
        default=None,
        help="覆写速度档位（例如 default=Standard / priority=Fast / ultrafast=Ultrafast）",
    )
    parser.add_argument(
        "--keep-worker-config",
        action="store_true",
        help="如果目标已存在 worker.config.toml，保留原文件不覆盖",
    )
    parser.add_argument(
        "--no-gemini-rules",
        action="store_true",
        help="不修改 ~/.gemini/GEMINI.md（只安装插件和 worker.config.toml）",
    )
    parser.add_argument(
        "--no-fallback-skill",
        action="store_true",
        help="不安装 CLI 兜底技能 ~/.gemini/config/skills/codex-worker",
    )
    parser.add_argument("--skip-doctor", action="store_true", help="跳过安装后的 doctor 体检")
    parser.add_argument("--dry-run", action="store_true", help="仅预览操作，不写入任何文件")

    args = parser.parse_args()
    gemini_home = Path(args.gemini_home).expanduser().resolve()
    codex_home = Path(args.codex_home).expanduser().resolve()

    python_exe = _resolve_python(args.python_exe)
    print(f"使用 Python: {python_exe}")

    plugin_dst = gemini_home / "config" / "plugins" / "codex-in-anti"
    _copy_tree_clean(PLUGIN_SRC, plugin_dst, dry_run=args.dry_run)
    mcp_path = _write_mcp_config(plugin_dst, python_exe, dry_run=args.dry_run)
    print(f"[OK] 插件与 MCP 已安装: {plugin_dst}")
    print(f"     mcp_config.json: {mcp_path}")

    if not args.no_fallback_skill and FALLBACK_SKILL_SRC.is_dir():
        skill_dst = gemini_home / "config" / "skills" / "codex-worker"
        _copy_tree_clean(FALLBACK_SKILL_SRC, skill_dst, dry_run=args.dry_run)
        print(f"[OK] CLI 兜底技能已安装: {skill_dst}")

    worker_dst, worker_bak, worker_written = _install_worker_config(
        codex_home,
        model=args.model,
        effort=args.effort,
        service_tier=args.service_tier,
        keep_existing=args.keep_worker_config,
        dry_run=args.dry_run,
    )
    if worker_written:
        print(f"[OK] Worker 配置已写入: {worker_dst}")
        if worker_bak:
            print(f"     原文件已备份至: {worker_bak}")
    else:
        print(f"[SKIP] 保留已有 Worker 配置: {worker_dst}")

    if not args.no_gemini_rules:
        gemini_dst, gemini_bak, action = _merge_gemini_rules(gemini_home, dry_run=args.dry_run)
        print(f"[OK] GEMINI.md 路由规则已处理 ({action}): {gemini_dst}")
        if gemini_bak:
            print(f"     原文件已备份至: {gemini_bak}")

    doctor_rc = 0
    if not args.skip_doctor and not args.dry_run:
        doctor_rc = _run_doctor(python_exe, plugin_dst, codex_home)

    print("\n=== 下一步 ===")
    print("1. 若本机尚未登录 OpenAI Codex CLI，请先在终端运行: codex login")
    print("2. 重启 Antigravity，并在 Plugins Manager 确认「Codex Worker (codex-in-anti)」已开启。")
    print("3. 新开对话即可默认通过 Codex Worker 执行编码任务；如需调整模型/速度，直接编辑 worker.config.toml。")
    return 0 if (args.dry_run or args.skip_doctor or doctor_rc == 0) else doctor_rc


if __name__ == "__main__":
    raise SystemExit(main())
