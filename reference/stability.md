---
description: "What stays the same across 1.x, what can change in any version, and how to update without surprises."
tags: [polarstrike-agentic, Reference, Versions]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Versions and stability

The current version is 1.0.0. The crate follows semantic versioning: a change that breaks your code or your stored data needs a 2.0.

## What stays the same in 1.x

| Promise | Why it matters |
| --- | --- |
| Public items are not removed or changed | Your code compiles after an update |
| Checkpoints, step records and bounds written today can be read by every later 1.x | A run that waits for approval survives an update |
| No security guarantee gets weaker | The [security model](../concepts/security-model.md) you reviewed stays true |
| Features only add | Turning one on does not change another |

The repository compares the public API and the stored formats against a recorded copy before each release, so a break cannot slip in unnoticed.

## What can change in any version

* The wording of errors, stop reasons, repair messages and the generated system prompt. Match on variants, not on text.
* The output of `to_mermaid()` and `to_dot()`.
* Delays, the order in which parallel tools finish, and other timing.
* New variants in enums and new fields in records. Keep a `_` arm, and ignore fields you do not know.

## Rust version

The minimum is Rust 1.88. Raising it is a minor version, never a patch, and is listed in the changelog.

## Deprecation

Where it is possible, an item is first marked as deprecated with the name of its replacement, and stays for at least one minor version. Where it is not, the changelog has a table with the code before and after.

## Update

{% code title="Terminal" %}
```sh
cargo update -p polarstrike-agentic
```
{% endcode %}

Read the [changelog](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/blob/main/CHANGELOG.md) first, then run your tests and your [evaluation](../guides/evaluation.md). The generated prompt can change between versions, and a model may react to it.

## Supported versions

Fixes go into the latest 1.x version. Today that is 1.0.

## Next steps

* [Feature flags](feature-flags.md)
* [Get help and contribute](../contributing.md)
