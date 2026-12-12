//! Stand-ins for the parts of a sample that belong to the reader: a database, a search index, a
//! worker. They only have to compile. `check-samples.py` copies this file into its build.

use polarstrike_agentic::prelude::*;
use polarstrike_agentic::tool::tool_async_trait;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

pub struct AnyTool;

#[tool_async_trait]
impl Tool for AnyTool {
    fn name(&self) -> &str {
        "any"
    }
    fn catalog_line(&self) -> String {
        "any {}".into()
    }
    async fn invoke(&self, _: &Value, _: &ToolContext<'_>) -> Result<Value, ToolError> {
        Ok(json!({}))
    }
}

pub struct Scripted(std::sync::Mutex<Vec<&'static str>>);

impl Scripted {
    pub fn new<const N: usize>(replies: [&'static str; N]) -> Self {
        Self(std::sync::Mutex::new(replies.to_vec()))
    }
}

#[tool_async_trait]
impl Provider for Scripted {
    async fn chat(&self, _: &ChatParams, _: &[Message]) -> Result<ChatReply, ProviderError> {
        Ok(ChatReply::new(self.0.lock().unwrap().remove(0)))
    }
}

pub fn order_status() -> AnyTool {
    AnyTool
}

pub async fn call_gateway(_: &str, _: &[Message]) -> Result<String, ProviderError> {
    Ok(String::new())
}

pub async fn stop_requested() {}

pub fn respond_with(_: &[Message]) {}

pub struct Orders;

impl Orders {
    pub async fn find(&self, _realm: &str, _id: &str) -> Option<Value> {
        None
    }
}

pub struct Database;

impl Database {
    pub async fn insert_once(&self, _: &str, _: &str) -> Result<bool, std::io::Error> {
        Ok(true)
    }
    pub async fn delete(&self, _: &str, _: &str) {}
    pub async fn insert(&self, _: &str, _: Value) -> Result<(), std::io::Error> {
        Ok(())
    }
}

pub struct Handbook;

#[tool_async_trait]
impl Retriever for Handbook {
    async fn retrieve(&self, _: &str, _: usize) -> Result<Vec<Document>, RetrieverError> {
        Ok(Vec::new())
    }
}

pub struct Corpus;

impl Corpus {
    pub async fn search(&self, _: &str, _: usize, _: &[String]) -> Result<Vec<Document>, RetrieverError> {
        Ok(Vec::new())
    }
}

pub struct Index;

impl Index {
    pub fn add(&mut self, _: Document) {}
}

pub struct NoteTable;

impl NoteTable {
    pub async fn save(&self, _: MemoryRecord) -> Result<(), MemoryError> {
        Ok(())
    }
    pub async fn find(&self, _: &str, _: usize, _: &[String]) -> Result<Vec<MemoryRecord>, MemoryError> {
        Ok(Vec::new())
    }
}

pub struct Notes {
    pub db: NoteTable,
}

pub struct Files;

impl Files {
    pub async fn write(&self, _: &str, _: &str) -> Result<(), std::io::Error> {
        Ok(())
    }
    pub async fn read(&self, _: &str) -> Result<String, std::io::Error> {
        Ok(String::new())
    }
}

pub struct Sessions;

impl Sessions {
    pub fn load(&self, _: &str) -> Result<SessionCheckpoint, std::io::Error> {
        Err(std::io::Error::other("stand-in"))
    }
    pub fn save(&self, _: &str, _: &SessionCheckpoint) -> Result<(), std::io::Error> {
        Ok(())
    }
    pub fn save_steps(&self, _: Vec<StepRecord>) -> Result<(), std::io::Error> {
        Ok(())
    }
}

pub struct LocalProcess;

impl LocalProcess {
    pub async fn exchange(&self, _: &Value) -> Result<Value, std::io::Error> {
        Ok(json!({}))
    }
}

#[derive(Debug, Deserialize)]
pub struct Ticket {
    pub id: u64,
    pub summary: String,
}

pub struct Login {
    pub workspace: String,
    pub user: String,
    pub permissions: Vec<String>,
}

pub struct ReplySpec;

#[derive(Debug, Deserialize)]
pub struct Reply {
    pub tone: String,
    pub reply: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Article {
    pub text: String,
    pub drafts: u32,
    pub approved: bool,
}

pub enum Change {
    Draft(String),
    Review(bool),
    Failed(String),
    Published(String),
}

impl GraphState for Article {
    type Update = Change;
    fn apply(&mut self, _: Change) {}
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Publication {
    pub address: String,
}

impl From<String> for Publication {
    fn from(address: String) -> Self {
        Self { address }
    }
}

impl GraphState for Publication {
    type Update = String;
    fn apply(&mut self, address: String) {
        self.address = address;
    }
}

pub struct Step;

#[tool_async_trait]
impl Node<Article> for Step {
    fn name(&self) -> &str {
        "rates"
    }
    async fn run(&self, _: &Article, _: &NodeContext) -> Result<Change, NodeError> {
        Ok(Change::Review(true))
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Order {
    pub waiting: Option<GraphCheckpoint<Article>>,
    pub approved: bool,
}

pub enum OrderChange {
    Waiting(Box<GraphCheckpoint<Article>>),
}

impl GraphState for Order {
    type Update = OrderChange;
    fn apply(&mut self, OrderChange::Waiting(checkpoint): OrderChange) {
        self.waiting = Some(*checkpoint);
    }
}
