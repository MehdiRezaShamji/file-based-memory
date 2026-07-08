# File-Based Memory

A Python AI agent that stores conversation history in a JSON file, allowing chats to persist across sessions. The agent supports multiple tools, automatic function calling, and real-time weather and time retrieval.

## Features

* Persistent conversation memory
* JSON-based chat history
* Multi-tool AI agent
* Automatic tool selection
* Weather lookup
* Local time lookup
* Open-Meteo API integration
* Groq API integration

## Installation

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key_here
```

## Run

```bash
python main.py
```

Type `quit` to exit.

## Tech Stack

* Python
* Requests
* python-dotenv
* JSON
* Groq API
* Open-Meteo API

## Memory

Conversation history is automatically saved to `conversation.json` and loaded when the application starts.
