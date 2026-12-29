"""Explicit GitHub Gist transport. Never used by the offline test path."""
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

from .core import validate_queue

FILENAME = "ai-apple-planner.json"
MAX_ATTEMPTS = 3


class GistTransportError(RuntimeError):
    pass


def _token() -> str:
    value = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not value:
        try:
            value = subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError) as exc:
            raise RuntimeError("请先用 gh auth login 登录，或设置 GH_TOKEN 环境变量") from exc
    if not value:
        raise RuntimeError("未取得 GitHub 凭证")
    return value


def _request(url: str, token: str, method: str = "GET", body: dict | None = None) -> dict:
    payload = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=payload, method=method, headers={
        "Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28", "Cache-Control": "no-cache, no-store",
        "Pragma": "no-cache", "User-Agent": "AI-Apple-Planner-local-candidate",
        **({"Content-Type": "application/json"} if payload is not None else {}),
    })
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                try:
                    return json.loads(response.read().decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise GistTransportError("Gist 返回内容不是有效 JSON") from exc
        except urllib.error.HTTPError as exc:
            retryable = exc.code == 429 or exc.code >= 500
            if not retryable or attempt == MAX_ATTEMPTS:
                raise GistTransportError(f"Gist 请求失败 (HTTP {exc.code})") from None
            delay = min(2 ** (attempt - 1), 4)
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            if retry_after and retry_after.isdigit():
                delay = min(int(retry_after), 4)
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt == MAX_ATTEMPTS:
                raise GistTransportError("Gist 网络请求失败，已达到重试次数") from None
            time.sleep(min(2 ** (attempt - 1), 4))


def fetch() -> dict:
    gid = os.environ.get("AI_APPLE_PLANNER_GIST_ID", "").strip()
    if not gid:
        raise RuntimeError("请设置 AI_APPLE_PLANNER_GIST_ID")
    base = os.environ.get("AI_APPLE_PLANNER_API_BASE", "https://api.github.com").rstrip("/")
    data = _request(f"{base}/gists/{gid}?t={time.time_ns()}", _token())
    content = data.get("files", {}).get(FILENAME, {}).get("content")
    if content is None:
        raise RuntimeError(f"Gist 缺少 {FILENAME}")
    return validate_queue(json.loads(content))


def publish(queue: dict) -> None:
    validate_queue(queue)
    gid = os.environ.get("AI_APPLE_PLANNER_GIST_ID", "").strip()
    if not gid:
        raise RuntimeError("请设置 AI_APPLE_PLANNER_GIST_ID")
    base = os.environ.get("AI_APPLE_PLANNER_API_BASE", "https://api.github.com").rstrip("/")
    _request(f"{base}/gists/{gid}", _token(), "PATCH",
             {"files": {FILENAME: {"content": json.dumps(queue, ensure_ascii=False, indent=2)}}})
