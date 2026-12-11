---
description: "Retry a short failure, switch to a second model, respect a rate limit and answer repeated requests from a cache."
tags: [polarstrike-agentic, Providers, Reliability]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Survive outages

Models time out, refuse requests and go down. Each wrapper on this page adds one behavior to a [provider](providers.md) and is a provider itself, so you can combine them.

## Retry a short failure

```rust
let provider = RetryProvider::new(known::openai(key))
    .with_max_retries(3)
    .with_base_delay(Duration::from_millis(500));
```

It tries again after a lost connection, a rate limit and a server error, and waits longer each time. If the provider says how long to wait, that time is used. It does not repeat a request that would fail the same way again, such as one with a wrong key.

## Switch to a second model

```rust
let provider = FallbackProvider::new(vec![
    Arc::new(known::openai(key)),
    Arc::new(known::ollama()),
])
.with_cooldown(Duration::from_secs(30));
```

Providers are tried in order. One that fails is skipped for the cooldown, so a run does not wait for it on every round.

Each gets the same model name from your `ChatParams`. Use endpoints that know that name, or a gateway that translates it.

The [record](records.md) shows which model answered each round, and `outcome.attributions()` lists them all.

## Respect a rate limit

```rust
let provider = RateLimitedProvider::new(known::ollama(), Duration::from_millis(250));
```

At least this much time passes between the start of two calls. Share one instance between all runs, because the spacing belongs to the instance.

## Answer repeated requests from a cache

```rust
let provider = CachedProvider::new(known::openai(key), Arc::new(InMemoryCache::new(1_000)))
    .with_namespace("acme");
```

An identical request gets the stored reply, without a call. The tokens are reported as `cached_tokens` and do not count against a budget. The namespace keeps customers apart: give each one its own.

Use this for tests, evaluations and repeated questions. `InMemoryCache` holds the number of replies you give it. For a shared cache, implement `ResponseCache` over your own store.

## Combine them

Order matters. Put the retry closest to the model, so a short failure is handled where it happened, and the cache on the outside, so a stored reply never waits:

```rust
let first = RetryProvider::new(known::openai(key)).with_max_retries(2);
let second = RetryProvider::new(known::ollama()).with_max_retries(2);

let provider = CachedProvider::new(
    RateLimitedProvider::new(
        FallbackProvider::new(vec![Arc::new(first), Arc::new(second)]),
        Duration::from_millis(100),
    ),
    Arc::new(InMemoryCache::new(1_000)),
)
.with_namespace("acme");
```

A streamed run works with all of them. A reply that has started to arrive is not retried, because the reader has already seen part of it.

## Remember the clock

Retries and waiting use up the [wall clock](../concepts/budgets.md) of the run. If you allow long retries, raise it. When everything fails, the run ends as `Failed` with the last error, and the record up to that point is complete.

## Next steps

* [Connect a model](providers.md)
* [Control spending](spending.md)
* [Outcomes, events and errors](../reference/outcomes.md)
