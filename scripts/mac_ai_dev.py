#!/usr/bin/env python3
"""
Mac-side ATAS C# indicator generator & auto-build/fix loop.
Uses only Python standard library so no extra pip packages are required.

Environment variables:
  OPENAI_BASE_URL  e.g. https://your-company-llm/v1  (or http://127.0.0.1:4000/v1 if using LiteLLM)
  OPENAI_API_KEY   your company API token (or LiteLLM master_key)
  OPENAI_MODEL     e.g. claude-3-7-sonnet-20250219 or gpt-4o
"""

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
CSPROJ = SRC_DIR / "AtasIndicators.csproj"
TEMPLATE_FILE = SRC_DIR / "SampleSmaIndicator.cs"
MAX_FIX_ATTEMPTS = 5


def call_llm(messages: list[dict[str, str]]) -> str:
    base_url = os.environ.get("OPENAI_BASE_URL", "").rstrip("/")
    api_key = os.environ.get("OPENAI_API_KEY", "")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o")

    if not base_url or not api_key:
        raise RuntimeError(
            "Please set OPENAI_BASE_URL and OPENAI_API_KEY environment variables first."
        )

    url = f"{base_url}/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LLM HTTP {e.code}: {body}") from e


def extract_csharp_code(text: str) -> str:
    match = re.search(r"```(?:csharp|cs)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip() + "\n"
    return text.strip() + "\n"


def run_build() -> tuple[bool, str]:
    proc = subprocess.run(
        ["dotnet", "build", str(CSPROJ), "-c", "Release"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, output


def git_push(commit_msg: str) -> None:
    subprocess.run(["git", "add", "src/"], cwd=str(REPO_ROOT), check=True)
    subprocess.run(["git", "commit", "-m", commit_msg], cwd=str(REPO_ROOT), check=True)
    subprocess.run(["git", "push"], cwd=str(REPO_ROOT), check=True)


def main() -> int:
    if len(sys.argv) >= 3:
        filename = sys.argv[1]
        requirement = " ".join(sys.argv[2:])
    else:
        filename = input("Target .cs filename (e.g. DeltaDivergenceIndicator.cs): ").strip()
        requirement = input("Indicator requirement: ").strip()

    if not filename.endswith(".cs"):
        filename += ".cs"

    target_file = SRC_DIR / filename
    template_code = TEMPLATE_FILE.read_text(encoding="utf-8") if TEMPLATE_FILE.exists() else ""

    system_prompt = (
        "You are an expert ATAS X (.NET 10, ATAS.Indicators) C# indicator developer.\n"
        "Output ONLY complete, compilable C# code inside a single ```csharp code block.\n"
        "Requirements:\n"
        "- Target framework is net10.0, namespace AtasCustomIndicators.\n"
        "- Inherit from ATAS.Indicators.Indicator.\n"
        "- Follow the style and patterns of the working template below.\n"
        "- Do not invent non-existent ATAS APIs.\n\n"
        f"Working template ({TEMPLATE_FILE.name}):\n```csharp\n{template_code}```"
    )

    messages: list[dict[str, str]] = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"Create ATAS C# indicator in file `{filename}`.\nRequirement:\n{requirement}",
        },
    ]

    for attempt in range(1, MAX_FIX_ATTEMPTS + 1):
        print(f"\n[Attempt {attempt}/{MAX_FIX_ATTEMPTS}] Calling LLM...")
        reply = call_llm(messages)
        code = extract_csharp_code(reply)
        target_file.write_text(code, encoding="utf-8")
        print(f"Wrote {target_file}")

        ok, build_output = run_build()
        if ok:
            print("Build SUCCEEDED!")
            ans = input("Commit and push to GitHub now? [y/N]: ").strip().lower()
            if ans == "y":
                git_push(f"feat: add/update {filename}")
                print("Pushed to GitHub.")
            return 0

        print("Build FAILED:\n" + build_output[-2000:])
        messages.append({"role": "assistant", "content": reply})
        messages.append(
            {
                "role": "user",
                "content": (
                    "The code failed `dotnet build` with the following errors. "
                    "Fix the code and output ONLY the full corrected C# file in a ```csharp block.\n\n"
                    f"```\n{build_output[-3000:]}\n```"
                ),
            }
        )

    print("Reached max fix attempts without a clean build.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
