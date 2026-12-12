#!/usr/bin/env python3
"""Compile every Rust sample in this space against the published crate, and run the whole programs.

A sample with a `main` becomes its own program. If the next code block on the page is titled
"Output", the program is run and has to print exactly that. Every other sample is a fragment: it is
compiled inside a function that provides the values the page has already introduced (`provider`,
`params`, `caller`, `recorder` and so on), with stand-ins from `scripts/stubs.rs` for the reader's
own database, search or worker.

    python scripts/check-samples.py            # build folder: target/samples
    python scripts/check-samples.py --dir D    # build somewhere else
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TITLE = r'(?:\{%\s*code[^%]*title="(?P<title>[^"]*)"[^%]*%\}\s*\n)?'
BLOCK = re.compile(TITLE + r"```(?P<lang>\w*)\n(?P<body>.*?)^```", re.S | re.M)

MANIFEST = """\
[package]
name = "samples"
version = "0.0.0"
edition = "2024"
publish = false

[workspace]

[dependencies]
polarstrike-agentic = { version = "1.0.0", features = ["schema", "tracing", "mcp"] }
reqwest = { version = "0.12", default-features = false, features = ["rustls-tls"] }
schemars = "0.8"
serde = { version = "1", features = ["derive"] }
serde_json = "1"
tokio = { version = "1", features = ["macros", "rt-multi-thread", "sync", "time"] }
"""

# What a fragment may use without introducing it: name, type.
VALUES = {
    "provider": "OpenAiCompat",
    "params": "ChatParams",
    "caller": "Caller",
    "recorder": "InMemoryRecorder",
    "registry": "ToolRegistry",
    "order_status": "stubs::AnyTool",
    "report": "stubs::AnyTool",
    "run_command": "stubs::AnyTool",
    "refund": "stubs::AnyTool",
    "read_contract": "stubs::AnyTool",
    "lawyer": "stubs::AnyTool",
    "outcome": "RunOutcome<String>",
    "session": "AgenticSession<JsonProtocol<TextAnswer>>",
    "checkpoint": "SessionCheckpoint",
    "memory": "Arc<InMemoryMemory>",
    "corpus": "stubs::Handbook",
    "key": "String",
    "token": "String",
    "image_base64": "String",
    "customer_message": "String",
    "system": "String",
    "question": "String",
    "document": "String",
    "page": "String",
    "reply": "String",
    "last_reply": "String",
    "run_id": "String",
    "prompt_tokens": "u64",
    "completion_tokens": "u64",
    "db": "stubs::Database",
    "store": "stubs::Files",
    "index": "stubs::Index",
    "ticket": "stubs::Ticket",
    "login": "stubs::Login",
    "extractor": "Extractor<'static>",
    "INSTRUCTIONS": "&'static str",
}

# Pages where a name means something else than in the table above.
OVERRIDES = {
    "workflows/build-a-workflow.md": {
        "recorder": "Arc<InMemoryRecorder>",
        "session": "GraphSession<'static, stubs::Article>",
        "graph": "&'static Graph<stubs::Article>",
        "fetch_rates": "stubs::Step",
        "yesterdays_rates": "stubs::Step",
        "publishing_graph": "Graph<stubs::Publication>",
    },
    "workflows/limit-and-record-a-workflow.md": {"session": "GraphSession<'static, stubs::Article>"},
    "workflows/wait-for-a-person.md": {
        "review_graph": "Arc<Graph<stubs::Article>>",
        "start_review": "fn(&stubs::Order) -> stubs::Article",
        "finish_review": "fn(stubs::Article, &stubs::Order) -> stubs::OrderChange",
    },
    "running/split-execution.md": {"store": "stubs::Sessions"},
    "operate/evaluation.md": {"order_status": None},
}

# Needs a FIPS toolchain to build, so it is read by a person instead.
SKIP = ("default_fips_provider",)


def pages() -> list[Path]:
    # The samples of the API reference come from the source of the package, which compiles them.
    return [p for p in sorted(ROOT.rglob("*.md"))
            if not {"target", ".git", ".gitbook", "api"} & set(p.relative_to(ROOT).parts)]


def collect() -> tuple[list[tuple[str, str, str | None]], list[tuple[str, str]]]:
    programs, fragments = [], []
    for page in pages():
        name = page.relative_to(ROOT).as_posix()
        blocks = list(BLOCK.finditer(page.read_text(encoding="utf-8")))
        for at, block in enumerate(blocks):
            if block["lang"] != "rust" or any(word in block["body"] for word in SKIP):
                continue
            if re.search(r"^(async )?fn main\(", block["body"], re.M):
                after = blocks[at + 1] if at + 1 < len(blocks) else None
                output = after["body"] if after and after["title"] == "Output" else None
                programs.append((name, block["body"], output))
            else:
                fragments.append((name, block["body"]))
    return programs, fragments


def fragment(name: str, at: int, body: str) -> str:
    values = {**VALUES, **OVERRIDES.get(name, {})}
    given = []
    for value, kind in values.items():
        if kind is None or not re.search(rf"\b{value}\b", body):
            continue
        mutable = "" if value.isupper() else "mut "
        given.append(f"    {mutable}{value}: {kind},")
    return (
        f"// {name}\npub async fn fragment_{at}(\n" + "\n".join(given)
        + "\n) -> Result<(), Box<dyn std::error::Error>> {\n" + body + "    Ok(())\n}\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=ROOT / "target" / "samples")
    folder = parser.parse_args().dir.resolve()
    programs, fragments = collect()

    sources = folder / "src"
    (sources / "bin").mkdir(parents=True, exist_ok=True)
    for old in (sources / "bin").glob("*.rs"):
        old.unlink()
    (folder / "Cargo.toml").write_text(MANIFEST, encoding="utf-8")
    (sources / "stubs.rs").write_text((ROOT / "scripts" / "stubs.rs").read_text(encoding="utf-8"), encoding="utf-8")

    head = (
        "#![allow(unused, dead_code, unreachable_code, unnameable_test_items)]\n"
        "mod stubs;\nuse std::sync::Arc;\nuse std::time::Duration;\n"
        "use polarstrike_agentic::prelude::*;\nuse serde::{Deserialize, Serialize};\n"
        "use serde_json::{Value, json};\nuse stubs::*;\n\n"
    )
    body = "\n".join(fragment(name, at, text) for at, (name, text) in enumerate(fragments))
    (sources / "lib.rs").write_text(head + body, encoding="utf-8")
    for at, (name, text, _) in enumerate(programs):
        (sources / "bin" / f"program_{at}.rs").write_text(
            f"// {name}\n#![allow(dead_code)]\n{text}", encoding="utf-8")

    print(f"{len(programs)} programs, {len(fragments)} fragments")
    if subprocess.run(["cargo", "build", "--jobs", "3"], cwd=folder).returncode:
        return 1

    failed = 0
    built = Path(os.environ.get("CARGO_TARGET_DIR", folder / "target")) / "debug"
    for at, (name, _, output) in enumerate(programs):
        if output is None:
            print(f"built     {name}")
            continue
        run = subprocess.run([str(built / f"program_{at}")], capture_output=True, text=True, encoding="utf-8", timeout=60)
        same = run.returncode == 0 and run.stdout.strip() == output.strip()
        print(f"{'ok       ' if same else 'DIFFERENT'} {name}")
        if not same:
            failed += 1
            print(f"--- page\n{output.strip()}\n--- program\n{run.stdout.strip()}\n{run.stderr.strip()}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
