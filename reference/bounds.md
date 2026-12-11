---
description: "Every limit on a run and a workflow, its default, how to change it and the reason you see when it is reached."
tags: [polarstrike-agentic, Reference, Budgets]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Bounds and stop reasons

## Limits of a run

| Set with | Default | Reason when reached |
| --- | --- | --- |
| `with_max_model_rounds` | 8 | `RoundsExhausted` |
| `with_max_tool_invocations` | 5 | None. The model is told to conclude. |
| `with_max_repairs` | 2 | `RepairsExhausted` |
| `with_wall_clock` | 120 seconds | `WallClockExceeded` |
| `with_max_steps` | 40 | `StepCapReached` |
| `with_max_total_tokens` | 250,000 | `TokenBudgetExhausted` |
| `with_max_cost_micros` | 5,000,000, which is 5.00 | `CostBudgetExhausted`, once prices are declared |
| `with_tool_result_cap_bytes` | 2,000 | None. The result is cut and marked. |
| `with_max_reply_bytes` | 32 MiB | None. The oversized reply counts as invalid and is repaired. |

Every method is called on `Bounds` and returns it, so calls can be chained. The fields are public and `Bounds` is serde data, so you can also load it from your configuration.

## Prices

| Set with | What it does |
| --- | --- |
| `with_pricing(Pricing)` | One price for every model |
| `with_model_pricing(name, Pricing)` | A price for one model |
| `with_pricing_table(PricingTable)` | A default and a list of models |

`Pricing::per_million(prompt, completion)` takes millionths of your currency for a million tokens. `Pricing::per_1k` takes them for a thousand. `with_cache_rates(read, write)` adds the prices for a provider's prompt cache.

## Stop reasons

| Reason | Text | `is_budget()` |
| --- | --- | --- |
| `RoundsExhausted` | model rounds exhausted | No |
| `RepairsExhausted` | protocol repairs exhausted | No |
| `WallClockExceeded` | wall clock exceeded | No |
| `StepCapReached` | step cap reached | No |
| `TokenBudgetExhausted` | token budget exhausted | Yes |
| `CostBudgetExhausted` | cost budget exhausted | Yes |
| `LedgerDenied` | spend ledger denied the next model call | Yes |
| `Cancelled` | given up by its driver | No |

Match on the reason, not on the text. The text can change in any version.

## Limits of a workflow

| Field of `GraphBounds` | Default | Reason when reached |
| --- | --- | --- |
| `max_super_steps` | 50 | `SuperStepsExhausted` |
| `max_node_visits` | 25 for each node | `NodeVisitCapReached` |
| `max_frontier` | 32 steps at the same time | `FrontierTooWide` |
| `wall_clock` | 600 seconds | `WallClockExceeded` |
| `max_total_tokens` | 1,000,000 | `TokenBudgetExhausted` |
| `max_cost_micros` | 20,000,000, which is 20.00 | `CostBudgetExhausted` |

A workflow that someone gave up has the reason `Cancelled`.

## Other limits

| What | Default | Change it with |
| --- | --- | --- |
| Time for one tool | 30 seconds | `with_timeout` on the tool |
| Time for a delegate | 300 seconds | `with_timeout` on the `DelegateTool` |
| Time for one HTTP request to a model | 120 seconds | Your own client |
| Runs a registry keeps track of | 4,096 | `ToolRegistry::with_tracked_run_cap` |
| Size of one attachment | 5 MiB | Fixed |

## Next steps

* [Budgets and honest stops](../concepts/budgets.md)
* [Control spending](../guides/spending.md)
* [Outcomes, events and errors](outcomes.md)
