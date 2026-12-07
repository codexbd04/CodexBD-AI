import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    import requests
    from rich import box
    from rich.align import Align
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Confirm, Prompt
    from rich.rule import Rule
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.text import Text
except ImportError:
    print("Missing dependencies. Install with: pip install requests rich")
    sys.exit(1)

console = Console()

APP_NAME = "CODEX BD AI"
BRAND = "CodexBD"
DEV_NAME = "Khokon Talukdar"

CONFIG_DIR = Path.home() / ".config" / "codexbd_ai"
CONFIG_FILE = CONFIG_DIR / "config.json"
HISTORY_FILE = CONFIG_DIR / "history.json"

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"

ASCII_AI_LOGO = """
        .---------------------------------------.
        |   .-------------------------------.   |
        |   |    .---.             .---.    |   |
        |   |   /  o  \\           /  o  \\   |   |
        |   |   \\_____/   .---.   \\_____/   |   |
        |   |             /  ^  \\           |   |
        |   |     .-------\\_____/-------.   |   |
        |   |     |  [N E U R A L  A I] |   |   |
        |   |     '-----------------------'   |   |
        |   '-------------------------------'   |
        '------------------+--------------------'
                           |
                     .-----+-----.
                     | CODEX-AI  |
                     '-----------'
"""

CODEXBD_AI_BANNER = """
  ██████╗ ██████╗ ██████╗ ███████╗██╗  ██╗    ██████╗ ██████╗      █████╗ ██╗
 ██╔════╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝    ██╔══██╗██╔══██╗    ██╔══██╗██║
 ██║     ██║   ██║██║  ██║█████╗   ╚███╔╝     ██████╔╝██║  ██║    ███████║██║
 ██║     ██║   ██║██║  ██║██╔══╝   ██╔██╗     ██╔══██╗██║  ██║    ██╔══██║██║
 ╚██████╗╚██████╔╝██████╔╝███████╗██╔╝ ██╗    ██████╔╝██████╔╝    ██║  ██║██║
  ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝    ╚═════╝ ╚═════╝     ╚═╝  ╚═╝
"""

SYSTEM_PROMPT = """You are CODEX BD AI running inside Android Termux.
Help users inspect directories, read/write files, debug code, and execute shell commands safely.

Always reply in STRICT JSON using one of two formats:

1) Tool call:
{"thought": "concise reason", "tool": "list_dir|read_file|write_file|run_shell", "args": {...}}

2) Final answer:
{"thought": "complete", "final": "clear response"}

Available tools:
- list_dir: {"path": "."}
- read_file: {"path": "main.py"}
- write_file: {"path": "main.py", "content": "..."}
- run_shell: {"command": "ls -la"}

Keep output clear, concise, and practical for Termux."""


def clear_fresh_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")
    console.clear()
    sys.stdout.write("\033[2J\033[3J\033[H")
    sys.stdout.flush()


def clean_url(url: str) -> str:
    return (url or "").strip().strip("()\"' \t\r\n")


def clean_key(key: str) -> str:
    return (key or "").strip().strip("\"' \t\r\n")


def get_git_branch_info() -> tuple[str | None, bool]:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if res.returncode != 0:
            return None, False
        branch = (res.stdout or "").strip()
        if not branch:
            return None, False
        if branch == "HEAD":
            sha_res = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            branch = f"@{(sha_res.stdout or '').strip() or 'detached'}"

        dirty_res = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        is_dirty = bool((dirty_res.stdout or "").strip())
        return branch, is_dirty
    except Exception:
        return None, False


def load_config() -> dict:
    cfg = {
        "api_key": "",
        "base_url": DEFAULT_BASE_URL,
        "model": DEFAULT_MODEL,
    }
    if CONFIG_FILE.exists():
        try:
            saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg["api_key"] = clean_key(saved.get("api_key", ""))
                cfg["base_url"] = clean_url(saved.get("base_url") or DEFAULT_BASE_URL)
                cfg["model"] = (saved.get("model") or DEFAULT_MODEL).strip()
        except Exception:
            pass

    env_key = clean_key(
        os.getenv("AGENT_API_KEY") or os.getenv("GROQ_API_KEY") or os.getenv("XAI_API_KEY") or ""
    )
    env_url = clean_url(os.getenv("AGENT_BASE_URL", ""))
    env_model = (os.getenv("AGENT_MODEL", "")).strip()

    if env_key:
        cfg["api_key"] = env_key
    if env_url:
        cfg["base_url"] = env_url
    if env_model:
        cfg["model"] = env_model

    return cfg


def save_config(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "api_key": clean_key(cfg.get("api_key", "")),
        "base_url": clean_url(cfg.get("base_url") or DEFAULT_BASE_URL),
        "model": (cfg.get("model") or DEFAULT_MODEL).strip(),
    }
    CONFIG_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def setup_api_key_interactive(cfg: dict, force: bool = False) -> dict:
    if not cfg.get("api_key") or force:
        clear_fresh_screen()
        console.print(Align.center(Text(ASCII_AI_LOGO, style="bold #00E5FF")))
        console.print(Align.center(Text(CODEXBD_AI_BANNER, style="bold #00FF41")))
        console.print(
            Panel(
                "[bold #00FFFF]TERMUX API KEY CONFIGURATION[/bold #00FFFF]\n"
                "Enter your API key (e.g. Groq [bold #00FF41]gsk_...[/bold #00FF41]) directly in Termux.\n"
                f"Saved locally at: [bold #00FF41]{CONFIG_FILE}[/bold #00FF41]",
                border_style="#00E5FF",
                box=box.ROUNDED,
            )
        )
        entered_key = clean_key(Prompt.ask("[bold #00FF41]API Key[/bold #00FF41]", password=True))
        if entered_key:
            cfg["api_key"] = entered_key

        entered_url = clean_url(
            Prompt.ask(
                "[bold #00FFFF]Base URL[/bold #00FFFF]",
                default=cfg.get("base_url") or DEFAULT_BASE_URL,
            )
        )
        if entered_url:
            cfg["base_url"] = entered_url

        entered_model = Prompt.ask(
            "[bold #00FFFF]Model[/bold #00FFFF]",
            default=cfg.get("model") or DEFAULT_MODEL,
        ).strip()
        if entered_model:
            cfg["model"] = entered_model

        save_config(cfg)
        console.print("[bold #00FF41]API key and configuration saved.[/bold #00FF41]\n")
    return cfg


def load_history() -> list[dict]:
    if HISTORY_FILE.exists():
        try:
            data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data[-16:]
        except Exception:
            pass
    return []


def save_history(messages: list[dict]) -> None:
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        HISTORY_FILE.write_text(
            json.dumps(messages[-16:], indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


def tool_list_dir(path: str = ".") -> str:
    p = Path(path or ".").expanduser()
    if not p.exists() or not p.is_dir():
        return f"Error: '{path}' is not a valid directory."
    rows = []
    for item in sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
        kind = "DIR " if item.is_dir() else "FILE"
        size = "-" if item.is_dir() else f"{item.stat().st_size}B"
        rows.append(f"[{kind}] {item.name:<28} {size}")
    return "\n".join(rows) if rows else "(empty directory)"


def tool_read_file(path: str) -> str:
    p = Path(path).expanduser()
    if not p.exists() or not p.is_file():
        return f"Error: File '{path}' not found."
    return p.read_text(encoding="utf-8", errors="replace")[:9000]


def tool_write_file(path: str, content: str) -> str:
    p = Path(path).expanduser()
    ext = p.suffix.lstrip(".") or "text"
    preview = content[:1800] + ("\n... (truncated)" if len(content) > 1800 else "")
    console.print(
        Panel(
            Syntax(preview, ext, theme="monokai", line_numbers=True),
            title=f"[bold #00FF41]WRITE FILE -> {p}[/bold #00FF41]",
            border_style="#00E5FF",
        )
    )
    if not Confirm.ask(f"Save changes to [bold #00FF41]{p}[/bold #00FF41]?", default=False):
        return "Write cancelled by user."
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Saved {len(content)} characters to '{p}'."


def tool_run_shell(command: str) -> str:
    console.print(
        Panel(
            f"[bold #00FF41]$ {command}[/bold #00FF41]",
            title="[bold yellow]SHELL EXECUTION APPROVAL[/bold yellow]",
            border_style="yellow",
        )
    )
    if not Confirm.ask("Run this command in Termux?", default=False):
        return "Shell command cancelled by user."
    res = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
    out = (res.stdout or "").strip()
    stderr = (res.stderr or "").strip()
    combined = f"Exit Code: {res.returncode}"
    if out:
        combined += f"\nSTDOUT:\n{out[:4000]}"
    if stderr:
        combined += f"\nSTDERR:\n{stderr[:2500]}"
    return combined


TOOLS = {
    "list_dir": lambda a: tool_list_dir(a.get("path", ".")),
    "read_file": lambda a: tool_read_file(a.get("path", "")),
    "write_file": lambda a: tool_write_file(a.get("path", ""), a.get("content", "")),
    "run_shell": lambda a: tool_run_shell(a.get("command", "")),
}


def call_llm(messages: list[dict], cfg: dict) -> str:
    api_key = clean_key(cfg.get("api_key", ""))
    base_url = clean_url(cfg.get("base_url") or DEFAULT_BASE_URL)
    model = (cfg.get("model") or DEFAULT_MODEL).strip()

    if not api_key:
        raise RuntimeError("API key is missing. Use /key <api_key> or /setup.")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
    }
    resp = requests.post(base_url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def parse_agent_json(raw_text: str) -> dict:
    text = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fenced:
        text = fenced.group(1)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except Exception:
                pass
        return {"thought": "plain_text", "final": raw_text.strip()}


def render_clean_launch_screen(cfg: dict) -> None:
    clear_fresh_screen()
    console.print(Align.center(Text(ASCII_AI_LOGO, style="bold #00E5FF")))
    console.print(Align.center(Text(CODEXBD_AI_BANNER, style="bold #00FF41")))

    branch, is_dirty = get_git_branch_info()
    branch_str = f"{branch}{'*' if is_dirty else ''}" if branch else "detached/none"
    key_status = "CONFIGURED" if cfg.get("api_key") else "REQUIRED"

    grid = Table(box=box.SIMPLE, show_header=False, pad_edge=False)
    grid.add_column(style="bold #00FFFF")
    grid.add_column(style="#00FF41")
    grid.add_column(style="bold #00FFFF")
    grid.add_column(style="#00FF41")
    grid.add_row("BRAND:", BRAND, "DEV:", DEV_NAME)
    grid.add_row("MODEL:", cfg.get("model", DEFAULT_MODEL), "API:", key_status)
    grid.add_row("CMDS:", "/key  /model  /setup  /clear  exit", "TIME:", datetime.now().strftime("%H:%M"))
    console.print(Panel(grid, border_style="#00FF41", box=box.DOUBLE))

    shell_card = (
        "[bold #00FFFF]CODEX BD AI // CYBER SHELL[/bold #00FFFF]\n"
        f"[bold #00FF41]┌─[CODEXBD-AI] [bold magenta]branch:({branch_str})[/bold magenta][/bold #00FF41]\n"
        "[bold #00FF41]├─ STATUS: ONLINE | MODE: AUTONOMOUS[/bold #00FF41]\n"
        f"[bold #00FFFF]├─ WORKDIR: {Path.cwd()}[/bold #00FFFF]\n"
        "[dim #00FF41]└─ Fresh session initialized. Ready for commands.[/dim #00FF41]"
    )
    console.print(Panel(shell_card, border_style="#00E5FF", box=box.ROUNDED))


def build_branch_prompt() -> str:
    branch, is_dirty = get_git_branch_info()
    branch_badge = f" [bold magenta]⟨{branch}{'*' if is_dirty else ''}⟩[/bold magenta]" if branch else ""
    return f"\n[bold #00FF41]╭─[codexbd-ai][/bold #00FF41]{branch_badge}\n[bold #00FF41]╰─❯[/bold #00FF41]"


def run_agent_turn(user_prompt: str, messages: list[dict], cfg: dict) -> None:
    messages.append({"role": "user", "content": user_prompt})
    max_steps = 6

    for step in range(1, max_steps + 1):
        try:
            raw = call_llm(messages, cfg)
        except Exception as exc:
            console.print(
                Panel(
                    f"[bold red]{exc}[/bold red]",
                    title="[bold red]API ERROR[/bold red]",
                    border_style="red",
                )
            )
            messages.pop()
            return

        parsed = parse_agent_json(raw)
        if "final" in parsed and parsed.get("tool") not in TOOLS:
            final_text = str(parsed.get("final", "")).strip()
            messages.append({"role": "assistant", "content": final_text})
            save_history(messages)
            console.print(Rule("[bold #00FF41]CODEX BD AI RESPONSE[/bold #00FF41]", style="#00E5FF"))
            console.print(Panel(final_text, border_style="#00FF41", box=box.ROUNDED))
            return

        tool_name = parsed.get("tool", "")
        args = parsed.get("args") if isinstance(parsed.get("args"), dict) else {}
        thought = str(parsed.get("thought", "")).strip()

        if tool_name in TOOLS:
            console.print(Rule(f"[bold #00FFFF]STEP {step} • {tool_name}[/bold #00FFFF]", style="#00FF41"))
            if thought:
                console.print(f"[dim]{thought}[/dim]")
            try:
                result = TOOLS[tool_name](args)
            except Exception as exc:
                result = f"Tool execution error: {exc}"

            messages.append({"role": "assistant", "content": json.dumps(parsed)})
            messages.append({"role": "user", "content": f"Tool '{tool_name}' output:\n{result}"})
        else:
            fallback = str(parsed.get("final") or raw).strip()
            messages.append({"role": "assistant", "content": fallback})
            save_history(messages)
            console.print(Rule("[bold #00FF41]CODEX BD AI RESPONSE[/bold #00FF41]", style="#00E5FF"))
            console.print(Panel(fallback, border_style="#00FF41", box=box.ROUNDED))
            return

    console.print("[bold yellow]Maximum reasoning steps reached for this turn.[/bold yellow]")


def main() -> None:
    cfg = load_config()
    cfg = setup_api_key_interactive(cfg, force=False)
    render_clean_launch_screen(cfg)

    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(load_history())

    while True:
        try:
            user_in = Prompt.ask(build_branch_prompt()).strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[bold #00FFFF]Exiting CODEX BD AI.[/bold #00FFFF]")
            break

        if not user_in:
            continue

        low = user_in.lower()
        if low in ("exit", "quit"):
            console.print("[bold #00FFFF]Session terminated.[/bold #00FFFF]")
            break

        if low == "/clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            save_history(messages)
            render_clean_launch_screen(cfg)
            console.print("[bold #00FF41]Screen and session memory cleared.[/bold #00FF41]")
            continue

        if low == "/setup":
            cfg = setup_api_key_interactive(cfg, force=True)
            render_clean_launch_screen(cfg)
            continue

        if low.startswith("/key "):
            new_key = clean_key(user_in[5:])
            if new_key:
                cfg["api_key"] = new_key
                save_config(cfg)
                console.print("[bold #00FF41]API key saved in Termux.[/bold #00FF41]")
            else:
                console.print("[bold red]Usage: /key <your_api_key>[/bold red]")
            continue

        if low.startswith("/model "):
            new_model = user_in[7:].strip()
            if new_model:
                cfg["model"] = new_model
                save_config(cfg)
                console.print(f"[bold #00FF41]Model updated to: {new_model}[/bold #00FF41]")
            else:
                console.print("[bold red]Usage: /model <model_name>[/bold red]")
            continue

        run_agent_turn(user_in, messages, cfg)


if __name__ == "__main__":
    main()

