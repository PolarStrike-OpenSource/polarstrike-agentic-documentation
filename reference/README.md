---
description: "Look up a feature, a limit, an outcome, a field or the reply format."
tags: [polarstrike-agentic, Reference]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Reference

These pages are for looking things up. To learn how something works, start with the [concepts](../concepts/how-a-run-works.md) or the [guides](../guides/providers.md).

| Look up | Page |
| --- | --- |
| What each Cargo feature adds and needs | [Feature flags](feature-flags.md) |
| Which module holds a type | [Modules](modules.md) |
| Every limit, its default and the reason a run stopped | [Bounds and stop reasons](bounds.md) |
| Every way a run, a tool or a provider can end | [Outcomes, events and errors](outcomes.md) |
| The fields of a recorded step and the numbers of a run | [Records and usage](records.md) |
| The JSON a model has to send | [Reply protocol](protocol.md) |
| Programs you can run | [Examples](examples.md) |
| What may change between versions | [Versions and stability](stability.md) |

## The API on docs.rs

Every public type and function is documented on [docs.rs/polarstrike-agentic](https://docs.rs/polarstrike-agentic), for exactly the version you select there. `use polarstrike_agentic::prelude::*;` brings in the types most programs need.

## Next steps

* [Modules](modules.md)
* [Examples](examples.md)
