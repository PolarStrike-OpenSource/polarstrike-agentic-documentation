---
description: "The 26 example programs in the repository, what each one shows and how to run it."
tags: [polarstrike-agentic, Reference, Examples]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Examples

The repository has 26 programs. All but two run without a key and without a network, because a script stands in for the model. Each has a page that explains it and a file with the output you should see.

{% code title="Terminal" %}
```sh
git clone https://github.com/PolarStrike-OpenSource/polarstrike-agentic
cd polarstrike-agentic
cargo run --example hello_run
```
{% endcode %}

## Start here

| Example | What it shows |
| --- | --- |
| [`hello_run`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/hello_run) | The shortest complete run |
| [`minimal_loop`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/minimal_loop) | A tool, a typed conclusion and limits |
| [`structured_extraction`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/structured_extraction) | One text into one struct |
| [`prompt_template`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/prompt_template) | Prompts that fail early |

## Tools and safety

| Example | What it shows |
| --- | --- |
| [`mcp_tools`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/mcp_tools) | A hostile MCP server, and what is refused. Needs `--features mcp`. |
| [`mcp_chatbot`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/mcp_chatbot) | A support chat over MCP tools that refunds exactly once. Needs `--features mcp`. |
| [`secrets_and_scanning`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/secrets_and_scanning) | A key that cannot be printed, and what a scanner finds and misses |
| [`hitl_approval`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/hitl_approval) | Approval in a workflow and inside a run |

## Documents and conversations

| Example | What it shows |
| --- | --- |
| [`rag_run`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/rag_run) | Answers from documents, one of them poisoned |
| [`multi_realm_rag`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/multi_realm_rag) | One index, two customers, and citations that can be checked |
| [`chat_history`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/chat_history) | A conversation that is shortened on the way |
| [`streaming_offline`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/streaming_offline) | Every event of a streamed run |

## Limits and failures

| Example | What it shows |
| --- | --- |
| [`cost_governance`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/cost_governance) | A gateway that moves a run to a more expensive model |
| [`spend_ledger`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/spend_ledger) | A monthly limit that stops the fourth run |
| [`resilient_provider`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/resilient_provider) | A region that is down, retries and a cache |
| [`pause_and_resume`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/pause_and_resume) | A run that continues in another process |
| [`cancel_a_run`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/cancel_a_run) | A stop that leaves a reason |
| [`split_relay`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/split_relay) | The model on another machine |

## Workflows

| Example | What it shows |
| --- | --- |
| [`reflection_graph`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/reflection_graph) | Draft and review until it is good |
| [`supervisor`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/supervisor) | One step that hands out work |
| [`resilient_workflow`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/resilient_workflow) | Retry, fallback and a workflow inside another |
| [`workflow_review`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/workflow_review) | A graph drawn for review before it runs |

## Quality and everything together

| Example | What it shows |
| --- | --- |
| [`eval_harness`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/eval_harness) | A changed prompt that a gate blocks |
| [`production_pipeline`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/production_pipeline) | Most of the crate in one program. Needs `--features "mcp,tracing"`. |

## Against a real model

| Example | What it needs |
| --- | --- |
| [`live_validation`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/live_validation) | A local [Ollama](https://ollama.com). No key. |
| [`live_advanced`](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/tree/main/examples/live_advanced) | The same |

## Next steps

* [Quickstart](../get-started/quickstart.md)
* [Go to production](../guides/production.md)
