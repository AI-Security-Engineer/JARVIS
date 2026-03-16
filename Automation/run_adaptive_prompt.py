#!/usr/bin/env python3
"""
JARVIS adaptive SLM prompt: try models and n_predict tiers until a satisfactory
response is returned. Ensures a response is always produced (fallback message if needed).
Uses config/slm-models.yaml for model roster and quality thresholds.
Runs as regular user; no sudo required.

Framework alignment (JARVIS): error control, structured logging, SDLC/SecDevOps best practices.
- Exit codes: 0 = success or fallback (response always returned), 2 = invalid input / missing prereqs.
- Logging: TIMESTAMP - COMPONENT - LEVEL - MESSAGE to logs/slm-throughput-lab/slm-adaptive-prompt.log.
- Errors: logged to stderr and log file; ERROR/CRITICAL also to errors/ for audit.
"""
from __future__ import annotations

import os
import sys
import time
from collections import Counter
from pathlib import Path

# Resolve paths early for log dir
_SCRIPT_DIR = Path(__file__).resolve().parent
_JARVIS_ROOT = _SCRIPT_DIR.parent
_LOG_DIR = _JARVIS_ROOT / "logs" / "slm-throughput-lab"
_ERROR_LOG_DIR = _LOG_DIR / "errors"
_COMPONENT = "slm-adaptive-prompt"

def _log(level: str, message: str) -> None:
    """Structured log: file (and errors/ for ERROR/CRITICAL). Per .cursor/rules/23-logging-and-visibility.md"""
    ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    line = f"{ts} - {_COMPONENT} - {level} - {message}\n"
    try:
        if not _LOG_DIR.exists():
            _LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_file = _LOG_DIR / "slm-adaptive-prompt.log"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(line)
        if level in ("ERROR", "CRITICAL"):
            _ERROR_LOG_DIR.mkdir(parents=True, exist_ok=True)
            with open(_ERROR_LOG_DIR / "slm-adaptive-prompt_errors.log", "a", encoding="utf-8") as f:
                f.write(line)
    except OSError:
        pass
    if level in ("ERROR", "CRITICAL", "WARNING"):
        sys.stderr.write(line)


def _warn_if_root() -> None:
    """Warn to stderr if running as root (e.g. Cursor launched with sudo)."""
    if getattr(os, "geteuid", lambda: -1)() == 0:
        _log("WARNING", "Running as root. Prefer running as a regular user (no sudo needed).")
        print(
            "run_adaptive_prompt: Running as root. Prefer running as a regular user (no sudo needed).",
            file=sys.stderr,
        )


# Resolve JARVIS root and lab path
SCRIPT_DIR = _SCRIPT_DIR
JARVIS_ROOT = _JARVIS_ROOT
LAB_DIR = JARVIS_ROOT / "Integrations" / "llama-throughput-lab"
CONFIG_PATH = JARVIS_ROOT / "config" / "slm-models.yaml"

if not LAB_DIR.is_dir():
    _log("ERROR", f"Lab not found at {LAB_DIR}")
    print("JARVIS adaptive prompt: lab not found at " + str(LAB_DIR), file=sys.stderr)
    sys.exit(2)
sys.path.insert(0, str(LAB_DIR))

try:
    import yaml
except ImportError:
    lab_venv = LAB_DIR / ".venv"
    _log("ERROR", "PyYAML required; install in lab venv (do not use system pip on Kali)")
    print("run_adaptive_prompt.py requires PyYAML. Do not use system pip (e.g. on Kali).", file=sys.stderr)
    print(f"Install in the lab venv: {lab_venv}/bin/pip install PyYAML", file=sys.stderr)
    print(f"If .venv is missing: python3 -m venv {lab_venv} && {lab_venv}/bin/pip install PyYAML", file=sys.stderr)
    sys.exit(2)

from tests.llama_server_test_utils import (
    extract_token_count,
    extract_tokens_per_second,
    post_json,
    start_llama_servers,
    start_nginx_round_robin,
)

# Reuse same content extraction as use-case script
def get_content(response):
    if isinstance(response, dict):
        for key in ("content", "text", "generated_text", "response"):
            if key in response:
                val = response[key]
                if isinstance(val, str):
                    return val
                if val is not None:
                    return str(val)
        if "choices" in response and response["choices"]:
            c = response["choices"][0]
            for key in ("text", "content", "message"):
                if key in c:
                    val = c[key]
                    if isinstance(val, dict) and "content" in val:
                        return val["content"] or ""
                    if isinstance(val, str):
                        return val
    return ""


def scope_to_response_only(content: str, prompt: str) -> str:
    """Strip the prompt from the start of content so we only use the model's completion (response tokens)."""
    if not content:
        return ""
    text = content.strip()
    prompt_clean = (prompt or "").strip()
    if not prompt_clean:
        return text
    # Exact prefix: content is "prompt + completion"
    if text.startswith(prompt_clean):
        return text[len(prompt_clean) :].strip()
    # Normalize whitespace (collapse newlines/spaces) and try again
    norm = lambda s: " ".join((s or "").split())
    pnorm = norm(prompt_clean)
    cnorm = norm(text)
    if cnorm.startswith(pnorm):
        # Remove prefix in normalized form, then approximate in original: take rest after first len(prompt_clean) chars
        # (better: find where prompt ends in content by scanning)
        rest_norm = cnorm[len(pnorm) :].strip()
        if not rest_norm:
            return ""
        # Map back: find rest_norm in text (after normalizing) and return from there
        words = text.split()
        pwords = prompt_clean.split()
        if len(words) >= len(pwords) and " ".join(words[: len(pwords)]) == " ".join(pwords):
            return " ".join(words[len(pwords) :]).strip()
        # Fallback: strip first line if it matches prompt first line
        first_line = text.split("\n")[0].strip()
        if prompt_clean.split("\n")[0].strip() and first_line.startswith(prompt_clean.split("\n")[0].strip()):
            return "\n".join(text.split("\n")[1:]).strip()
    return text


def load_config():
    if not CONFIG_PATH.is_file():
        return {"models": [], "min_tokens_satisfactory": 2, "n_predict_tiers": [256, 512, 768, 1024]}
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return {
        "model_dir": data.get("model_dir", ""),
        "models": data.get("models", []),
        "min_tokens_satisfactory": data.get("min_tokens_satisfactory", 2),
        "n_predict_tiers": data.get("n_predict_tiers", [256, 512, 768, 1024]),
    }


def resolve_model_path(raw_path: str, jarvis_root: Path, model_dir: str) -> Path:
    p = Path(raw_path)
    if p.is_absolute() and p.is_file():
        return p
    if not p.is_absolute() and model_dir:
        candidate = jarvis_root / model_dir / p.name if not str(p).startswith(model_dir) else jarvis_root / p
    else:
        candidate = jarvis_root / raw_path
    if candidate.is_file():
        return candidate
    if p.is_file():
        return p
    return candidate  # caller checks existence


def n_predict_from_prompt_size(num_chars: int) -> int:
    if num_chars < 150:
        return 128
    if num_chars < 400:
        return 256
    if num_chars < 800:
        return 512
    if num_chars < 1600:
        return 768
    return 1024


def is_satisfactory(content: str, token_count: int, min_tokens: int) -> bool:
    text = (content or "").strip()
    if not text or text == "(no content)":
        return False
    return token_count >= min_tokens


# Outdated facts: (prompt_trigger_substring, response_phrase) — reject when prompt is about X and response says wrong thing
# NIST CSF 2.0 has six functions (Govern, Identify, Protect, Detect, Respond, Recover); 1.1 had five.
_OUTDATED_FACT_TRIGGERS = (
    ("nist csf 2.0", "five core functions"),
    ("csf 2.0", "five core functions"),
)

# Openings that usually mean the model echoed the question or asked back instead of answering
_NONANSWER_STARTS = (
    "i am looking for guidance",
    "i am looking for ",
    "could you provide",
    "could you explain",
    "can you provide",
    "can you explain",
    "i need guidance",
    "i would like to know",
    "i would like guidance",
)


def is_echo_or_nonanswer(content: str, prompt: str) -> bool:
    """Treat as unsatisfactory if the response rephrases the question instead of answering."""
    text = (content or "").strip().lower()
    if len(text) < 30:
        return False
    first = text[:120].strip()
    for start in _NONANSWER_STARTS:
        if first.startswith(start):
            return True
    # High overlap: first 80 chars of response are mostly from prompt (rephrased question)
    prompt_lower = (prompt or "").lower()
    words_first = set(first.split()[:25])
    if not words_first:
        return False
    prompt_words = set(prompt_lower.split())
    overlap = sum(1 for w in words_first if len(w) > 2 and w in prompt_words)
    if overlap >= min(14, len(words_first) - 2):  # most of first sentence is prompt words
        return True
    return False


def contains_outdated_fact(content: str, prompt: str) -> bool:
    """Reject when the prompt is about a topic and the response contains a known wrong/outdated phrase."""
    if not content or not prompt:
        return False
    text = (content or "").strip().lower()
    prompt_lower = (prompt or "").lower()
    for prompt_trigger, response_phrase in _OUTDATED_FACT_TRIGGERS:
        if prompt_trigger in prompt_lower and response_phrase in text:
            return True
    return False


def is_repetitive_short(content: str, min_response_chars: int = 100) -> bool:
    """Reject when the response is repetitive: same line/paragraph repeated (2+ times when short, 3+ anytime)."""
    text = (content or "").strip()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return False
    # Same line repeated 3+ times (catches "five core functions" paragraph repeated)
    line_counts = Counter(lines)
    for line, count in line_counts.items():
        if len(line) > 40 and count >= 3:
            return True
    # Short response with same line twice
    if len(text) < min_response_chars and len(lines) >= 2 and lines[0] == lines[1]:
        return True
    return False


def looks_truncated(content: str) -> bool:
    """Heuristic: response may be cut off (e.g. hit n_predict) and could be continued."""
    if not content or len(content) < 20:
        return False
    text = content.rstrip()
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines:
        return False
    last_line = lines[-1].strip()
    # Incomplete bullet: last line is a bullet item but doesn't end with . ! ? "
    bullet_starts = ("*", "**", "- ", "•", "• ")
    if last_line:
        for b in bullet_starts:
            if last_line.startswith(b) and last_line[-1:] not in ".!?\"":
                return True
    tail = text[-80:] if len(text) > 80 else text
    if not tail:
        return False
    # Ends mid-list, mid-sentence, or at a colon/bullet
    truncation_markers = ("*", " *", "- ", ":\n", ":\n\n", " -", "\n*", "\n- ", ".\n*")
    return any(tail.endswith(m) or tail == m for m in truncation_markers) or tail[-1] in "*:-"


def main() -> int:
    # Exit codes: 0 = success or fallback, 2 = invalid input / prereqs (Framework: error control)
    _warn_if_root()
    _log("INFO", "Starting adaptive prompt run")
    # Prompt: from file or stdin
    prompt_file = None
    if len(sys.argv) >= 2 and sys.argv[1]:
        prompt_file = Path(sys.argv[1])
        if not prompt_file.is_file():
            _log("ERROR", f"Not a file: {prompt_file}")
            print(f"Not a file: {prompt_file}", file=sys.stderr)
            return 2
    if prompt_file:
        prompt = prompt_file.read_text(encoding="utf-8").strip()
        _log("INFO", f"Prompt from file: {prompt_file}")
    else:
        if sys.stdin.isatty():
            print(
                "No prompt file given. Reading from stdin — enter your prompt and press Ctrl+D when done.",
                file=sys.stderr,
            )
            print(
                "Or: slm-adaptive-prompt.sh /path/to/prompt.txt   or   echo 'your prompt' | slm-adaptive-prompt.sh",
                file=sys.stderr,
            )
        prompt = sys.stdin.read().strip()
    if not prompt:
        _log("ERROR", "No prompt provided (file or stdin)")
        print("No prompt provided (file or stdin).", file=sys.stderr)
        return 2

    config = load_config()
    _log("INFO", f"Config loaded: {CONFIG_PATH}")
    models_cfg = config.get("models") or []
    min_tokens = config.get("min_tokens_satisfactory", 2)
    n_predict_tiers = config.get("n_predict_tiers", [256, 512, 768, 1024])
    model_dir = config.get("model_dir", "")

    # Resolve model paths; keep only existing files
    roster = []
    for m in models_cfg:
        path_val = m.get("path") if isinstance(m, dict) else m
        if not path_val:
            continue
        resolved = resolve_model_path(str(path_val), JARVIS_ROOT, model_dir)
        if resolved.is_file():
            roster.append({"path": str(resolved), "label": m.get("label", resolved.name) if isinstance(m, dict) else resolved.name})
        else:
            _log("WARNING", f"Skip missing model: {resolved}")
            print(f"Skip missing model: {resolved}", file=sys.stderr)

    if not roster:
        _log("ERROR", "No models in roster or paths missing")
        print("No models in roster or paths missing. Check config/slm-models.yaml and LLAMA_MODEL_PATH.", file=sys.stderr)
        fallback = "No local SLM model available. Add a model to config/slm-models.yaml or set LLAMA_MODEL_PATH."
        print(fallback)
        _log("INFO", "Exiting with fallback (no roster); exit 0")
        return 0

    initial_n = n_predict_from_prompt_size(len(prompt))
    n_values = [initial_n]
    for t in n_predict_tiers:
        if t > initial_n and t not in n_values:
            n_values.append(t)
    n_values.sort()

    base_port = int(os.environ.get("LLAMA_SERVER_BASE_PORT", "9000"))
    nginx_port = int(os.environ.get("LLAMA_NGINX_PORT", "9088"))
    ready_timeout = int(os.environ.get("LLAMA_READY_TIMEOUT", "300"))
    server_args = (os.environ.get("LLAMA_SERVER_ARGS", "--threads 6 --threads-http 2 --parallel 2") or "").split()
    instances = 1  # single instance for adaptive loop to keep startup fast

    # Request timeout: scale with n_predict so large completions don't time out on slow hardware.
    # LLAMA_REQUEST_TIMEOUT can extend (or set a floor); we never use less than the scaled value.
    def _request_timeout(n: int) -> int:
        computed = max(300, 90 + n // 2)  # e.g. 768 -> 474s, 1024 -> 602s
        env_val = os.environ.get("LLAMA_REQUEST_TIMEOUT", "").strip()
        if env_val.isdigit():
            return max(computed, int(env_val))  # env can only extend, not shorten
        return computed

    max_n_predict = max(n_values + [2048])
    for model_index, model_info in enumerate(roster):
        model_path = model_info["path"]
        label = model_info["label"]
        os.environ["LLAMA_MODEL_PATH"] = model_path
        # Fast-fail only for the first (smallest) model: skip rest of n_values after one bad response
        # so we don't burn 4 attempts on 360M. For 1.7B and later, try every n_predict tier.
        model_failed_once = False
        fast_fail_this_model = model_index == 0
        for n_predict in n_values:
            if model_failed_once and fast_fail_this_model:
                break
            _log("INFO", f"Trying model={label} n_predict={n_predict}")
            print(f"Trying {label} n_predict={n_predict}...", file=sys.stderr)
            start = time.time()
            try:
                with start_llama_servers(
                    instances,
                    base_port=base_port,
                    extra_args=server_args,
                    ready_timeout_s=ready_timeout,
                ) as servers:
                    base_url = servers[0]["base_url"]
                    if instances > 1:
                        upstreams = [(s["host"], s["port"]) for s in servers]
                        with start_nginx_round_robin(upstreams, listen_port=nginx_port, listen_host=servers[0]["host"]) as proxy:
                            base_url = proxy["base_url"]
                            resp = post_json(
                                f"{base_url}/completion",
                                {"prompt": prompt, "n_predict": n_predict, "temperature": 0.2, "stream": False},
                                timeout=_request_timeout(n_predict),
                            )
                    else:
                        resp = post_json(
                            f"{base_url}/completion",
                            {"prompt": prompt, "n_predict": n_predict, "temperature": 0.2, "stream": False},
                            timeout=_request_timeout(n_predict),
                        )
                    content = get_content(resp)
                    content = scope_to_response_only(content, prompt)
                    tokens = extract_token_count(resp)
                    tps = extract_tokens_per_second(resp) if tokens else 0
                    elapsed = time.time() - start
                    print(f"  [{tokens} tokens, {tps:.1f} tok/s, {elapsed:.1f}s]", file=sys.stderr)
                    if not is_satisfactory(content, tokens, min_tokens):
                        _log("INFO", f"Rejected: {label} n_predict={n_predict} tokens={tokens} (below min)")
                        if fast_fail_this_model:
                            model_failed_once = True
                        continue
                    if is_echo_or_nonanswer(content, prompt):
                        _log("WARNING", f"Rejected echo/non-answer: {label} n_predict={n_predict}")
                        print("  (rejected: echo/non-answer, trying next)", file=sys.stderr)
                        continue
                    if is_repetitive_short(content):
                        _log("WARNING", f"Rejected repetitive/short response: {label} n_predict={n_predict}")
                        print("  (rejected: repetitive/short, trying next)", file=sys.stderr)
                        continue
                    if contains_outdated_fact(content, prompt):
                        _log("WARNING", f"Rejected outdated fact (e.g. CSF 2.0 five vs six): {label} n_predict={n_predict}")
                        print("  (rejected: outdated fact, trying next)", file=sys.stderr)
                        continue
                    # Satisfactory; check for truncation and retry once with higher n_predict (same server)
                    if looks_truncated(content) and n_predict < max_n_predict:
                        retry_n = min(n_predict * 2, max_n_predict)
                        print(f"  Response may be truncated, retrying with n_predict={retry_n}...", file=sys.stderr)
                        try:
                            resp2 = post_json(
                                f"{base_url}/completion",
                                {"prompt": prompt, "n_predict": retry_n, "temperature": 0.2, "stream": False},
                                timeout=_request_timeout(retry_n),
                            )
                            content2 = scope_to_response_only(get_content(resp2), prompt)
                            tokens2 = extract_token_count(resp2)
                            if is_satisfactory(content2, tokens2, min_tokens) and (len(content2 or "") > len(content or "")):
                                content, tokens = content2, tokens2
                                print(f"  [{tokens} tokens after retry]", file=sys.stderr)
                        except Exception as retry_err:
                            _log("WARNING", f"Truncation retry failed: {retry_err}")
                            pass
                _log("INFO", f"Success: {label} n_predict={n_predict} tokens={tokens}")
                print(content.strip())
                return 0
            except Exception as e:
                _log("ERROR", f"Attempt failed model={label} n_predict={n_predict}: {e}")
                print(f"  Error: {e}", file=sys.stderr)

    # Fallback: always return something (exit 0 per design)
    _log("WARNING", "No satisfactory response; returning fallback message")
    print("The local SLM(s) could not produce a satisfactory response for this prompt. Try a larger model or simplify the prompt.", file=sys.stderr)
    print("The local SLM(s) could not produce a satisfactory response for this prompt. Try a larger model or simplify the prompt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
