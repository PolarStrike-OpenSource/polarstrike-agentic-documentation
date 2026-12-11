---
description: "Connect several steps into a graph with branches, loops, parallel work, retries and a pause for approval."
tags: [polarstrike-agentic, Workflows]
publishedAt: "2026-12-12"
updatedAt: "2026-12-12"
---

# Build a workflow

A run lets the model choose the next tool. A workflow is for when you know the steps: draft, review, publish. Each step is a node, and the edges between them are yours. A node can be a plain function, a whole run or another workflow.

## Decide whether you need one

| You have | Use |
| --- | --- |
| One question, some tools, one conclusion | A [run](../concepts/how-a-run-works.md) |
| Fixed steps, some of which ask a model | A workflow |
| A run that sometimes needs a specialist | [Delegation](delegation.md) |

## Write your first graph

This one drafts a text, reviews it and goes back until the review passes.

{% code title="src/main.rs" %}
```rust
use polarstrike_agentic::prelude::*;
use serde::{Deserialize, Serialize};

/// What the steps share.
#[derive(Clone, Serialize, Deserialize)]
struct Article {
    text: String,
    drafts: u32,
    approved: bool,
}

/// What a step may change.
enum Change {
    Draft(String),
    Review(bool),
}

impl GraphState for Article {
    type Update = Change;

    fn apply(&mut self, change: Change) {
        match change {
            Change::Draft(text) => {
                self.text = text;
                self.drafts += 1;
            }
            Change::Review(approved) => self.approved = approved,
        }
    }
}

#[tokio::main]
async fn main() -> Result<(), GraphBuildError> {
    let draft = FnNode::new("draft", |article: Article| async move {
        let text = format!("Version {} of the article.", article.drafts + 1);
        Ok::<_, NodeError>(Change::Draft(text))
    });
    let review = FnNode::new("review", |article: Article| async move {
        Ok::<_, NodeError>(Change::Review(article.drafts >= 2))
    });

    let graph = Graph::builder()
        .node(draft)
        .node(review)
        .entry("draft")
        .edge("draft", "review")
        .conditional("review", |article: &Article| {
            let next = if article.approved { END } else { "draft" };
            vec![next.to_string()]
        })
        .build()?;

    let start = Article {
        text: String::new(),
        drafts: 0,
        approved: false,
    };
    let mut session = GraphSession::new(&graph, GraphBounds::default(), start);

    match GraphRunner::new().run(&mut session).await {
        GraphOutcome::Finished { state } => println!("{} ({} drafts)", state.text, state.drafts),
        other => println!("did not finish: {other:?}"),
    }
    Ok(())
}
```
{% endcode %}

{% code title="Output" %}
```text
Version 2 of the article. (2 drafts)
```
{% endcode %}

A node reads the state and returns an update. It never changes the state itself: `apply` does, in one place. That is what makes parallel steps safe to combine.

`build()` checks the wiring before anything runs. An edge to a node that does not exist, a node with no way out and a node nothing leads to are all errors that name the node.

## Connect the steps

| You want | Write |
| --- | --- |
| One step after another | `.edge("draft", "review")` |
| The end | `.edge("publish", END)` |
| Several steps at the same time | `.fan_out("collect", ["web", "files"])` |
| A choice made while it runs | `.conditional("review", \|state\| vec!["draft".into()])` |
| A pause for a person | `.interrupt_before("publish")` |

Parallel steps join at the next node they share. It runs once, after all of them.

{% hint style="warning" %}
A node has one outgoing connection. A second `.edge` from the same node replaces the first. Use `.fan_out` to start several steps.
{% endhint %}

## Use a run as a step

`AgenticNode` is a whole [run](../concepts/how-a-run-works.md) inside a step, with its own tools, limits and conclusion. One closure turns the state into the question, the other turns the outcome into an update.

```rust
let draft = AgenticNode::new(
    "draft",
    Arc::new(known::ollama()),
    ChatParams::new("llama3.2"),
    TextAnswer::new(),
    |article: &Article| format!("Improve this article:\n{}", article.text),
    |outcome, _article: &Article| match outcome {
        RunOutcome::Finished { output, .. } => Change::Draft(output),
        other => Change::Failed(format!("the draft did not finish: {other:?}")),
    },
)
.instructions_text("You are a technical writer.")
.for_caller(Caller::new("article-42").with_realm("acme"))
.with_recorder(recorder);
```

Give a run that did not finish its own place in the state, and have your conditional edge check it. If you return an empty draft instead, the next step reviews an empty draft and the graph ends as `Finished`. `Finished` says the graph reached the end, not that every step worked.

Without `.for_caller`, the node has no permissions and its tools with requirements are refused.

## Retry, or fall back

Wrap a step that can fail. The wrapper keeps the name of the step, so your edges stay the same.

```rust
let rates = RetryNode::new(fetch_rates)
    .with_max_retries(2)
    .with_base_delay(Duration::from_millis(200));

let rates = FallbackNode::new("rates", rates, yesterdays_rates);
```

The second step runs only when the first has used up its retries. Each attempt is recorded.

{% hint style="warning" %}
A retry runs the whole step again. Wrap only steps that are safe to repeat, or protect their tools with an [idempotency store](permissions-and-effects.md#survive-a-restart).
{% endhint %}

## Reuse a workflow inside another

`SubgraphNode::mapped` runs one graph as a step of another. You say how the outer state becomes the inner one, and how the result comes back:

```rust
let publish = SubgraphNode::mapped(
    "publish",
    Arc::new(publishing_graph),
    |article: &Article| Publication::from(article.text.clone()),
    |publication, _article| Change::Published(publication.address),
);
```

If the inner workflow can pause for a person, add `.on_interrupt(...)` to keep its checkpoint in the outer state and `.resuming_from(...)` to hand it back.

## Wait for a person

`interrupt_before("publish")` stops the graph before that step and gives you a checkpoint.

```rust
match GraphRunner::new().run(&mut session).await {
    GraphOutcome::Interrupted { nodes, checkpoint } => {
        println!("waiting before {nodes:?}");
        let saved = serde_json::to_string(&checkpoint)?;

        // Later, after a person has approved.
        let checkpoint: GraphCheckpoint<Article> = serde_json::from_str(&saved)?;
        let mut session = GraphSession::resume(&graph, GraphBounds::default(), checkpoint);
        session.resume_from_interrupt(Some(Change::Review(true)))?;
        let outcome = GraphRunner::new().run(&mut session).await;
        println!("{outcome:?}");
    }
    other => println!("{other:?}"),
}
```

The decision is an ordinary update, applied before the step runs. Pass `None` to continue without changing anything.

## Limit the whole workflow

`GraphBounds` covers every step together:

| Limit | Default |
| --- | --- |
| Rounds of steps | 50 |
| Visits to one node | 25 |
| Steps at the same time | 32 |
| Wall clock | 600 seconds |
| Tokens across all steps | 1,000,000 |
| Cost across all steps | 20.00 |

A loop that never ends becomes `GraphOutcome::Stopped` with the limit it reached. A run inside a step also has its own [bounds](../concepts/budgets.md).

## Watch and record it

```rust
let trail = InMemoryGraphRecorder::new();
let outcome = GraphRunner::new()
    .with_recorder(&trail)
    .run_streamed(&mut session, &mut |event| {
        if let GraphEvent::NodeFinished { node, duration_ms } = event {
            println!("{node} took {duration_ms} ms");
        }
    })
    .await;
```

{% hint style="warning" %}
A workflow keeps no record unless you attach a recorder. A single run always does, so this is easy to miss. Give each `AgenticNode` its own recorder as well if you want its inner steps.
{% endhint %}

## Review the graph before it runs

`graph.to_mermaid()` and `graph.to_dot()` draw the graph as text. Put the result in a pull request, where Mermaid is shown as a picture. Steps that wait for a person have their own shape, and a conditional edge points to a question mark, because its target is only known at run time.

## Start from a ready-made shape

The two shapes people build most often are in `graph::presets`:

* `reflection(maker, critic, done)` repeats two steps until `done` says stop.
* `supervisor(lead, workers, route)` lets one step hand out work until `route` returns `None`.

## Next steps

* [Ask a person before an action](approvals.md)
* [Delegate to a specialist](delegation.md)
* [Bounds and stop reasons](../reference/bounds.md)
