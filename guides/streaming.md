---
description: "Show an answer while it is written and report each tool as it runs."
tags: [polarstrike-agentic, Streaming]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Stream a run

A run with tools can take a while. Streaming tells you what is happening: which tool is running, and the answer as the model writes it. The run itself is the same, with the same checks and limits.

## Show the answer as it arrives

Use `ask_streamed` and pass a closure that receives each event.

```rust
use std::io::Write;

let outcome = AgenticBuilder::text(&provider, params, RunContext::new(&caller, &recorder))
    .instructions("You answer questions about orders.")
    .tool(order_status)
    .ask_streamed("Where is my order A-1001?", &mut |event| match event {
        RunnerEvent::ToolStarted { tool } => println!("running {tool}"),
        RunnerEvent::AnswerDelta(text) => {
            print!("{text}");
            std::io::stdout().flush().ok();
        }
        _ => {}
    })
    .await;
```

`AnswerDelta` carries only the text meant for the reader. `TokenDelta` carries everything the model writes, JSON included, so use it for logs and not for people.

`RunnerEvent` can gain new variants in a later version. Keep the `_` arm.

## Wait for the outcome before you act

What you stream has not been checked yet. The check runs when the reply is complete, and a reply that fails it is repaired. Show the stream, then use `outcome` for anything that matters:

* `Finished`: replace the streamed text with `output`.
* `Stopped` or `Failed`: tell the person that the answer was not completed.

## Send events to a browser

The closure is called in order and cannot wait, so pass each event on through a channel:

```rust
let (sender, receiver) = tokio::sync::mpsc::unbounded_channel::<String>();

let outcome = AgenticBuilder::text(&provider, params, RunContext::new(&caller, &recorder))
    .ask_streamed("Where is my order A-1001?", &mut |event| {
        if let RunnerEvent::AnswerDelta(text) = event {
            // A closed channel means the reader has left. The run still finishes.
            let _ = sender.send(text);
        }
    })
    .await;
```

Give `receiver` to your response: server-sent events, a WebSocket or a chunked body.

## Stream a typed conclusion

`AnswerDelta` needs to know which field holds the text for the reader. `TextAnswer` says it is `answer`. For your own [spec](../get-started/typed-conclusions.md), name the field:

```rust
impl FinishSpec for ReplySpec {
    type Output = Reply;

    fn contract(&self) -> String {
        r#""tone":"friendly|formal","reply":"<the message to send>""#.into()
    }

    fn validate(&self, value: &Value) -> Result<Reply, String> {
        serde_json::from_value(value.clone()).map_err(|_| "`tone` and `reply` are required".into())
    }

    fn streaming_field(&self) -> Option<&str> {
        Some("reply")
    }
}
```

Without it, the run streams its other events and no `AnswerDelta`.

## Next steps

* [Outcomes, events and errors](../reference/outcomes.md)
* [Hold a conversation](conversations.md)
* [Pause, resume and cancel](pause-and-resume.md)
