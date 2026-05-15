# Shared content

The FANTASIA components to query Large Language Models (LLMs) share the same set of basic functions and data types to make it easy to switch between one another. 

## Data types

### GPTRoleTypeEnum

This enum type defines the set of roles that can be used in a GPT based query. Values are:

* SYSTEM: indicates the system prompt;
* ASSISTANT: indicates the machine chat role;
* USER: indicates the user;
* FUNCTION: indicates a request for a call to a function.

### ChatTurnStruct

This structure defines a chat turn. Its fields are:

* Role: a GPTRoleTypeEnum indicating the role for the described turn;
* Content: a string representing the turn content.

## Events

### Incoming GPTResponse

This event fires when the LLM has provided its answer.

Data:

* GPT Response: the answer provided by the LLM;
* Role: a GPTRoleType representing the role specified by the LLM to interpret its answer.

### Incoming GPTStreamResponse

This event fires when the LLM has provided the next chunk of its answer during streaming.

Data:

* GPT Response: the answer chunk provided by the LLM;
* Role: a GPTRoleType representing the role specified by the LLM to interpret its answer;
* End Stream: a boolean indicating whether this is the last chunk.

### Incoming Sentence Response

This event fires during streaming when a complete sentence has been assembled from the stream chunks. This is particularly useful for feeding sentences to a TTS pipeline while streaming is still in progress.

Data:

* GPT Response: a complete sentence extracted from the stream;
* Role: a GPTRoleType representing the role;
* End Stream: a boolean indicating whether this is the last sentence.

# OpenAI-Compatible (Unified)

The **OpenAICompatibleComponent** is a single, unified LLM component that can connect to any service exposing an OpenAI-compatible chat completions API. It replaces the separate Ollama, Groq, and OpenAI components with a single flexible component that supports built-in presets and fully custom configurations.

<p align="center">
  <img src="images/openai_compatible_config.png"/>
</p>

## Data types

### ELLMProvider

Built-in provider presets:

- **Custom** -- Fully user-defined URL and settings
- **OpenAI** -- OpenAI API (api.openai.com)
- **Groq** -- Groq accelerated inference
- **Ollama** -- Local Ollama instance
- **LMStudio** -- Local LM Studio server
- **vLLM** -- vLLM inference server

### FOpenAICompatibleConfig

Configuration structure for the component:

- `URL` (FString) -- Chat completions endpoint URL (default: `https://api.openai.com/v1/chat/completions`)
- `APIKey` (FString) -- API key for authentication
- `DefaultModel` (FString) -- Model name to use (default: `gpt-4-turbo-preview`)
- `TimeoutSeconds` (int32) -- HTTP request timeout (range: 1-300, default: 60)
- `bRequiresAuth` (bool) -- Whether to send the API key in the Authorization header (default: true)

## Configuration

The component exposes a single `Config` property of type FOpenAICompatibleConfig. You can either configure it manually or use one of the preset factory functions.

## Functions

<p align="center">
  <img src="images/llm_functions.png"/>
</p>

### Get Chat Completion
Queries the LLM with the provided chat history.

Input:

* Messages: a list of ChatTurnStruct representing the conversation history;
* Stream: a boolean indicating whether to use streaming mode (default: false);
* ModelOverride: an optional string to override the default model for this request.

### Apply Provider Preset
Applies a built-in configuration preset for a known provider, setting the URL, default model, and authentication requirements automatically.

Input:

* Provider: an ELLMProvider value selecting the provider preset.

### Static Preset Factories

These static Blueprint Pure functions return pre-configured FOpenAICompatibleConfig values:

* **Make OpenAI Config** -- Returns configuration for OpenAI API
* **Make Groq Config** -- Returns configuration for Groq
* **Make Ollama Config** -- Returns configuration for local Ollama (localhost:11434, no auth)
* **Make LM Studio Config** -- Returns configuration for local LM Studio
* **Make vLLM Config** -- Returns configuration for vLLM server

## Events

<p align="center">
  <img src="images/llm_events.png"/>
</p>

The component fires the shared **Incoming GPTResponse**, **Incoming GPTStreamResponse**, and **Incoming Sentence Response** events described in the Shared content section above.

# LangGraph

The **LangGraphComponent** provides integration with [LangGraph](https://github.com/langchain-ai/langgraph) for multi-turn agent conversations. It connects to a LangGraph server to create conversation threads and send queries to LangGraph assistants, with support for both standard and streaming responses.

<p align="center">
  <img src="images/langgraph_config.png"/>
</p>

## Configuration

- `endpoint` (FString) -- LangGraph server hostname or IP address
- `port` (int) -- LangGraph server port

## Functions

<p align="center">
  <img src="images/langgraph_functions.png"/>
</p>

### Create LangGraph thread
Creates a new conversation thread on the LangGraph server.

Input:

* threadID: a string identifier for the new thread.

### Delete LangGraph thread
Deletes an existing conversation thread.

Input:

* threadID: the identifier of the thread to delete.

### LangGraph query
Sends a query to a LangGraph assistant within a conversation thread.

Input:

* messages: a list of ChatTurnStruct representing the conversation;
* threadID: the thread to send the query to;
* assistantID: the LangGraph assistant to query;
* model: the model for the assistant to use (default: `openai/gpt-4o`);
* recursionLimit: maximum recursion depth for the agent (default: 10);
* stream: a boolean indicating whether to use streaming mode (default: false).

## Events

<p align="center">
  <img src="images/langgraph_events.png"/>
</p>

### IncomingLangGraphResponse

Fires when the LangGraph assistant has provided its complete answer.

Data:

* LangGraph Response: the answer from the assistant;
* Role: a GPTRoleType representing the role.

### IncomingLangGraphStreamResponse

Fires when the next chunk of the assistant's answer is available during streaming.

Data:

* LangGraph Response: the answer chunk;
* Role: a GPTRoleType representing the role;
* End Stream: a boolean indicating whether this is the last chunk.

### IncomingLangGraphSentenceResponse

Fires during streaming when a complete sentence has been accumulated from the stream chunks. Streamed assistant text is buffered until sentence-ending punctuation is detected, then flushed as a single sentence. Particularly useful for feeding sentences to a TTS pipeline while streaming is still in progress; the final call has `End Stream` set to true with whatever text remained in the buffer.

Data:

* LangGraph Response: a complete sentence extracted from the stream;
* Role: a GPTRoleType representing the role;
* End Stream: a boolean indicating whether this is the last sentence.

### LangGraphThreadCreateResponse

Fires when a thread creation request completes.

Data:

* threadID: the identifier of the created thread.

---

# Ollama (Deprecated)

> **DEPRECATED**: OllamaComponent is deprecated and will be removed in a future release. Use the **OpenAI-Compatible** component with the Ollama preset instead. Call `ApplyPreset(Ollama)` or use `MakeOllamaConfig()`.

The Ollama component allows to connect to an Ollama instance, allowing you to host your own LLM server running open source models.

## Configuration

The configuration section of the component has the following fields:

* Endpoint: the address of the server running Ollama (e.g. "localhost")
* Port: the port Ollama is listening to (Default value: 11434)
* Default model: llama3

# Groq (Deprecated)

> **DEPRECATED**: GroqComponent is deprecated and will be removed in a future release. Use the **OpenAI-Compatible** component with the Groq preset instead. Call `ApplyPreset(Groq)` or use `MakeGroqConfig()`.

The Groq component provides access to the accelerated inference service provided by Groq for most of the open source models available.

## Configuration

The configuration section of the component has the following fields:

* Key: the secret key of your Groq subscription
* Default model: llama3-8b-8192

# OpenAI (Deprecated)

> **DEPRECATED**: OpenAIComponent is deprecated and will be removed in a future release. Use the **OpenAI-Compatible** component with the OpenAI preset instead. Call `ApplyPreset(OpenAI)` or use `MakeOpenAIConfig()`.

The OpenAI component provides access to the models provided by OpenAI. Check out the [video](https://www.youtube.com/watch?v=MMluEH7ciyo&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=7&ab_channel=FANTASIA) for an example.

## Configuration

The configuration section of the component has the following fields:

* Key: the secret key of your OpenAI subscription
* Default model: gpt-4-turbo-preview
