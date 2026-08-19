# CodeBase Agent

A lightweight, read-only AI agent that can inspect any local codebase and answer questions using actual repository evidence.

## Features

* 🔍 Search code and configuration
* 📂 Explore repository structure
* 📄 Read source files with line numbers
* 🤖 LLM-driven tool selection
* 💬 Interactive CLI with conversation history
* 🔒 Read-only — cannot modify or execute code

## Architecture

```text
User Question
     ↓
    LLM
     ↓
Tool Selection
     ↓
┌──────────────┬──────────────┬──────────────┐
│ list_files   │ search_code  │ read_file    │
└──────────────┴──────────────┴──────────────┘
     ↓
 Tool Results
     ↓
    LLM
     ↓
Final Answer
```

## Setup

Create the Conda environment:

```bash
conda create -n codebase python=3.11
conda activate codebase
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

## Run

```bash
python main.py --repo "C:\path\to\your\repository"
```

Example:

```bash
python main.py --repo "C:\projects\my-project"
```

Then ask:

```text
You: Where is authentication implemented?

You: Which database does this project use?

You: Explain the RAG pipeline.

You: exit
```

## Tools

* `list_files` — explores the repository structure.
* `search_code` — searches source/configuration files for keywords.
* `read_file` — reads files inside the selected repository with line numbers.

## Current Limitations

* Read-only
* No code execution
* No file modification
* No embeddings or vector database
* No autonomous coding
* Basic keyword-based repository search

## Roadmap

* Better code search and context retrieval
* Stronger file/line citations
* Code structure and dependency analysis
* Semantic search
* Optional code modification and testing

**V0 goal:** Understand and demonstrate the fundamental LLM → tool selection → tool execution → observation → final answer agent loop.
