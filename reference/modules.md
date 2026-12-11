---
description: "Where each type lives, which feature it needs, and the guide that shows how to use it."
tags: [polarstrike-agentic, Reference, API]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Modules

Start with `polarstrike_agentic::prelude::*`. It exports nearly everything below. The table tells you where to look on [docs.rs](https://docs.rs/polarstrike-agentic).

## Always available

| Module | Main types | Guide |
| --- | --- | --- |
| `session` | `AgenticSession`, `SessionConfig`, `Turn`, `ModelReply`, `ToolOutcome`, `SessionCheckpoint` | [How a run works](../concepts/how-a-run-works.md) |
| `protocol` | `FinishSpec`, `TextAnswer`, `JsonProtocol`, `Protocol`, `Action` | [Return a typed conclusion](../get-started/typed-conclusions.md) |
| `bounds` | `Bounds`, `Pricing`, `PricingTable`, `StopReason` | [Budgets and honest stops](../concepts/budgets.md) |
| `content` | `Provenance`, `Fence`, `MarkerScanner`, `chunk_text`, `chunk_text_indexed`, `estimate_tokens` | [Trusted and untrusted content](../concepts/trust.md) |
| `prompt` | `SystemPromptBuilder`, `GroundingBuilder` | [Compose prompts](../guides/prompts.md) |
| `template` | `PromptTemplate`, `TemplateValues`, `TemplateError` | [Compose prompts](../guides/prompts.md) |
| `context` | `ContextStrategy`, `EvidenceCompactor`, `TranscriptWindow` | [Hold a conversation](../guides/conversations.md) |
| `message` | `Message`, `Role`, `Attachment` | [Connect a model](../guides/providers.md) |
| `step` | `StepRecord`, `StepKind`, `Usage`, `Attribution` | [Records and usage](records.md) |
| `secret` | `SecretString`, `scrub` | [Security model](../concepts/security-model.md) |

## With `client`

| Module | Main types | Guide |
| --- | --- | --- |
| `agentic_runner` | `AgenticBuilder`, `AgenticRunner`, `GatedBuilderRun`, `native_toolset` | [Quickstart](../get-started/quickstart.md) |
| `runner` | `Runner`, `RunContext`, `RunOutcome`, `RunnerEvent`, `ToolGate` | [Outcomes, events and errors](outcomes.md) |
| `provider` | `Provider`, `ChatParams`, `ChatReply`, `known`, and one module per adapter and wrapper | [Connect a model](../guides/providers.md), [Survive outages](../guides/resilience.md) |
| `tool` | `Tool`, `TypedTool`, `ToolRegistry`, `Caller`, `ToolError`, `IdempotencyStore`, `DelegateTool` | [Build tools](../guides/tools.md), [Control what a tool may do](../guides/permissions-and-effects.md) |
| `extract` | `Extractor`, `ExtractReport`, `ExtractError` | [Extract structured data](../guides/extraction.md) |
| `retriever` | `Retriever`, `RetrievalTool`, `RetrievalFilter`, `Document` | [Answer from your documents](../guides/retrieval.md) |
| `memory` | `MemoryStore`, `RecallTool`, `InMemoryMemory`, `VectorMemory` | [Give a run memory](../guides/memory.md) |
| `embedding` | `Embedder`, `OpenAiCompatEmbeddings`, `cosine_similarity` | [Give a run memory](../guides/memory.md#search-by-meaning) |
| `graph` | `Graph`, `GraphSession`, `GraphRunner`, `GraphBounds`, the node types, `presets` | [Build a workflow](../guides/workflows.md) |
| `ledger` | `SpendLedger`, `LedgerVerdict` | [Control spending](../guides/spending.md) |
| `record` | `Recorder`, `InMemoryRecorder`, `DiscardRecorder` | [Keep a record of every step](../guides/records.md) |
| `eval` | `EvalCase`, `evaluate`, `evaluate_concurrent`, `Gate`, `check_gates` | [Test and evaluate](../guides/evaluation.md) |

## With other features

| Module | Feature | Main types |
| --- | --- | --- |
| `mcp` | `mcp` | `McpClient`, `McpToolset`, `McpTool`, `HttpTransport`, `McpTransport` |
| `telemetry` | `tracing` | `workflow_span`, `chat_span`, `tool_span` |

## Traits you can implement

| Trait | To connect | Attribute |
| --- | --- | --- |
| `Provider` | A model or a gateway | `provider::provider_async_trait` |
| `Tool` | An action that holds state | `tool::tool_async_trait` |
| `Recorder` | Your database | `tool::tool_async_trait` |
| `IdempotencyStore` | A shared record of effects | `tool::tool_async_trait` |
| `SpendLedger` | A budget across runs | `tool::tool_async_trait` |
| `Retriever`, `MemoryStore`, `Embedder` | Your search, notes or embeddings | `tool::tool_async_trait` |
| `ResponseCache` | A shared cache of replies | `provider::provider_async_trait` |
| `McpTransport` | An MCP server over another connection | `mcp::mcp_async_trait` |
| `FinishSpec`, `GraphState`, `ContextStrategy` | Your conclusion, workflow state or shortening rule | None, these are not async |

Put the attribute on your `impl` block. All three names refer to the same macro, so you do not need `async-trait` in your own project.

## Next steps

* [Feature flags](feature-flags.md)
* [Examples](examples.md)
