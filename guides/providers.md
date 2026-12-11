---
description: "Use a hosted or local model, set its options, reach it through your own HTTP client, or write a provider of your own."
tags: [polarstrike-agentic, Providers]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Connect a model

A provider sends one conversation to a model and returns one reply. You create it with a key you already hold, and pass it to the run. Nothing is read from the environment behind your back.

## Choose a provider

| Model host | Create it with |
| --- | --- |
| OpenAI | `known::openai(key)` |
| Anthropic | `AnthropicNative::new("https://api.anthropic.com", key)` |
| Google Gemini | `GeminiNative::new(key)` |
| Azure OpenAI | `AzureOpenAi::new(endpoint, deployment, key)` |
| Mistral AI, Groq, DeepSeek | `known::mistral(key)`, `known::groq(key)`, `known::deepseek(key)` |
| Together AI, Fireworks AI | `known::together(key)`, `known::fireworks(key)` |
| xAI, Perplexity, Cohere | `known::xai(key)`, `known::perplexity(key)`, `known::cohere(key)` |
| Moonshot, Alibaba Qwen | `known::moonshot(key)`, `known::qwen(key)` |
| OpenRouter, Hugging Face | `known::openrouter(key)`, `known::huggingface(key)` |
| Ollama, LM Studio, vLLM on this machine | `known::ollama()`, `known::lm_studio()`, `known::vllm()` |
| Anything else that speaks the OpenAI chat format | `OpenAiCompat::new(base_url, Some(key))` |

Amazon Bedrock works through a gateway that offers the OpenAI format. Google Vertex works through `GeminiNative::with_base_url` behind a proxy that adds your token.

{% hint style="info" %}
The OpenAI format has been tested end to end against live local models. The Anthropic and Gemini adapters are tested against a mock server and the published formats. If one of them behaves differently for you, please [open an issue](../contributing.md).
{% endhint %}

## See which models an endpoint offers

```rust
let provider = known::ollama();
for model in provider.list_models().await? {
    println!("{model}");
}
```

An endpoint that has no list returns an empty one.

## Set the options of a call

`ChatParams` holds the model name and the options every provider shares. The temperature starts at 0.1, which keeps answers steady from one run to the next.

```rust
let params = ChatParams::new("llama3.2")
    .with_temperature(0.0)
    .with_max_tokens(1_024);
```

`with_max_tokens` limits one reply. To limit the whole run, use [bounds](../concepts/budgets.md).

For an option that only one provider has, add it to the request body yourself. Some reasoning models also refuse a temperature, so you can leave it out:

```rust
let params = ChatParams::new("a-reasoning-model")
    .without_temperature()
    .with_provider_params(json!({ "reasoning_effort": "high" }));
```

Your fields are added last and replace what the provider set. Never put text from a model or a customer in them.

## Use native function calling

By default the framework asks the model to reply in JSON, which works with every model. Models trained for function calling are often more reliable with their own format. Tell the provider which tools exist, and the run that its replies are native:

```rust
use polarstrike_agentic::agentic_runner::native_toolset;

let registry = ToolRegistry::new().register(order_status);
let provider = known::ollama().with_native_tools(native_toolset(&registry, &TextAnswer::new()));

let outcome = AgenticBuilder::text(&provider, params, RunContext::new(&caller, &recorder))
    .registry(registry)
    .native_tools()
    .ask("Where is my order A-1001?")
    .await;
```

All four provider types support it.

## Reuse the start of a long prompt

In a run with several rounds, each round sends the same instructions again. Providers with prompt caching charge less for the part they have seen. Mark it with one option:

```rust
let params = ChatParams::new("claude-sonnet-5-5").with_prompt_cache(PromptCache::System);
```

`PromptCache::SystemAndTranscript` also marks the conversation so far, which pays off in long runs with many tools. `AnthropicNative` sends the markers. Endpoints that cache on their own ignore the option.

Writing to the cache costs more than a normal token, so measure it: `outcome.usage().cache_hit_percent()` should rise during a long run. To have [budgets](../concepts/budgets.md) use the reduced price, declare it with `Pricing::with_cache_rates`.

## Bring your own HTTP client

Pass a client for a private certificate authority, an outgoing proxy, client certificates or a different timeout:

```rust
let http = reqwest::Client::builder()
    .proxy(reqwest::Proxy::all("http://proxy.example.com:3128")?)
    .timeout(Duration::from_secs(90))
    .build()?;

let provider = OpenAiCompat::new("https://models.example.com/v1", None).with_http_client(http);
```

Add `reqwest` 0.12 to your project for this. Your client is used exactly as you built it, including its timeout. The built-in one waits up to 120 seconds.

## Send an image

```rust
let message = Message::user("What does this screenshot show?")
    .with_attachment(Attachment::base64("image/png", image_base64));

let outcome = AgenticBuilder::text(&provider, params, RunContext::new(&caller, &recorder))
    .run(vec![message])
    .await;
```

Attachments work with every provider type, up to 5 MiB each. A system message cannot carry one.

{% hint style="warning" %}
Text inside an image passes neither the fence nor the scanner. Read [Trusted and untrusted content](../concepts/trust.md#what-this-does-not-do) before you attach images that other people sent.
{% endhint %}

## Write your own provider

Implement `Provider`. Only `chat` is required.

{% code title="A provider for your own gateway" %}
```rust
use polarstrike_agentic::provider::provider_async_trait;

struct Gateway;

#[provider_async_trait]
impl Provider for Gateway {
    fn id(&self) -> &str {
        "gateway"
    }

    async fn chat(
        &self,
        params: &ChatParams,
        messages: &[Message],
    ) -> Result<ChatReply, ProviderError> {
        let text = call_gateway(&params.model, messages).await?;
        Ok(ChatReply::new(text)
            .with_usage(120, 34)
            .served_by(self.id(), &params.model))
    }
}
```
{% endcode %}

Return the reply exactly as the model wrote it. Report the token counts and the model the endpoint says it used, because [budgets](../concepts/budgets.md) and [records](records.md) rely on them.

## Next steps

* [Survive outages](resilience.md)
* [Control spending](spending.md)
* [Stream a run](streaming.md)
