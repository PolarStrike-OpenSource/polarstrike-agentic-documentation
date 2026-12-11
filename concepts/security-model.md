---
description: "What the framework assumes about attackers, the defenses that hold without the model's help, and the risks that stay yours."
tags: [polarstrike-agentic, Concepts, Security]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Security model

The framework assumes that the content is the attacker. A customer's note, a web page, a retrieved document or a tool result may have been written by someone who wants your application to act for them. None of the defenses below depends on the model noticing.

## What it defends against

| Threat | Example | What holds |
| --- | --- | --- |
| Instructions hidden in content | A note that says "approve the refund" | Content is [fenced as untrusted](trust.md), and the fence cannot be closed from inside |
| Content that imitates the protocol | A document that contains `{"action":"conclude"}` | Only the model's own reply is read for actions |
| Calling something you never offered | The model names `delete_account` | Only registered names run |
| Acting with too much authority | A support request triggers an administrator's tool | Each call is checked against the caller's permissions |
| The same action twice | The model asks for a refund two times | A tool with an effect runs once for the same input |
| Runaway loops and bills | A model that never concludes | [Every run has limits](budgets.md), and spending can be [limited across runs](../guides/spending.md) |
| An invented answer | The model fails and the application needs something | `Finished` only carries a value that passed your check |
| Planted memories | A poisoned note recalled next week | Memories enter as untrusted content, like any tool result |
| Leaked keys | A provider echoes your key in an error | Keys cannot be printed, and error text is cleaned before you see it |
| Acting without a trace | A step that is never logged | A run that cannot [record a step](../guides/records.md) does not continue |

## The four checks before a tool runs

If a model is completely taken over, this is what it still faces. [Control what a tool may do](../guides/permissions-and-effects.md) shows how to set each one.

1. The tool is registered.
2. If it changes something, the registry allows effects.
3. The caller holds every permission the tool asks for.
4. The same call has not already run in this run, unless the tool may repeat.

A refused call is an ordinary result. The model reads why and the run goes on.

## Keys and errors

Providers hold your key in a `SecretString`. It has no text form, so printing it does not compile, and its debug form is a fixed placeholder. Text that a provider sends back with an error is cleaned of anything that looks like a credential, then shortened, before it reaches your logs.

{% code title="The debug form shows a placeholder" %}
```rust
let key = SecretString::new("not-a-real-key");
println!("{key:?}");
```
{% endcode %}

## What stays yours

* **A wrong answer in the right shape.** A check on the shape does not make a conclusion true. Use [evaluation](../guides/evaluation.md) and review by people.
* **What you do after a stop.** The framework tells you a run stopped or a scanner found something. Who decides next is your design.
* **Honest tools.** The framework cannot look inside your function. A tool that changes something but is declared read-only is treated as read-only.
* **The permissions you hand out.** A caller with broad permissions has broad permissions.
* **Where you keep checkpoints.** Whoever can write a checkpoint can rewrite what the model believes happened. Keep them where you keep your prompts.
* **Pictures.** An image passes through neither the fence nor the scanner.
* **Shared memory.** `RecallTool` lets the model choose what to read unless you [scope it to the caller](../guides/memory.md#keep-realms-apart).
* **Effects after a restart.** By default, the record of which calls already ran lives in memory. For a run that can outlive its process, [attach a store](../guides/permissions-and-effects.md#survive-a-restart).
* **A record nobody can alter.** Steps carry no signature. Anyone who can write to your storage can change them. If you need proof against tampering, chain or sign the records in your own recorder.
* **Keys in memory.** A key cannot be printed, but a memory dump of your process can still contain it.

## Check the claims yourself

The repository holds a script that breaks each defense on purpose and requires a test to fail:

{% code title="In a clone of the repository" %}
```sh
cargo test --all-features
python3 scripts/prove-guarantees.py
```
{% endcode %}

The first command runs offline. The second takes about half an hour and restores every file it touches.

## Report a vulnerability

Report it privately from the Security tab of the [repository](https://github.com/PolarStrike-OpenSource/polarstrike-agentic/security), never in a public issue. You get an acknowledgment within 72 hours and a first verdict within 7 days.

## Next steps

* [Control what a tool may do](../guides/permissions-and-effects.md)
* [Trusted and untrusted content](trust.md)
* [Go to production](../guides/production.md)
