# Shared content

The FANTASIA components to query Large Language Models (LLMs) share the same set of basic functions and data types to make it easy to switch between one another. 

## Data types

### ChatGPTRoleTypeEnum

This enum type defines the set of roles that can be used in a GPT based query. Values are:

* SYSTEM: indicates the system prompt;
* ASSISTANT: indicates the machine chat role;
* USER: indicates the user;
* FUNCTION: indicates a request for a call to a function.

### ChatTurnStruct

This structure defines a chat turn. Its fields are:

* Role: a ChatGPTRoleTypeEnum indicating the role for the described turn;
* Content: a string representing the turn content.

## Functions

<p align="center">
  <img src="https://github.com/user-attachments/assets/a5930002-91ed-4c3c-b63e-859ee699900d"/>
</p>

### GetChatGPTCompletion

This function queries the LLM with the provided chat history, prompt and model.

Input:

* Messages: a list of chat turns preceding the current one;
* Model: a string representing the model to be queried.

## Events

<p align="center">
  <img src="https://github.com/user-attachments/assets/3a96f3af-738c-40fa-a02c-89b20c4436c3"/>
</p>

### Incoming ChatGPTCompletion

This event fires when the LLM has provided its answer.

Data:

* ChatGPT Response: the answer provided by the LLM;
* Role: a string representing the role specified by the LLM to interpret its answer.

# Ollama

The Ollama component allows to connect to an Ollama instance, allowing you to host your own LLM server running open source models.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/27c42e52-f432-4fc8-8495-be4e2551124c"/>
</p>

The configuration section of the component has the following fields:

* Endpoint: the address of the server running Ollama (e.g. "localhost")
* Port: the port Ollama is listening to (Default value: 11434)

# Groq

The Groq component provides access to the accelerated inference service provided by Groq for most of the open source models available.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/5eb9c22c-7e0d-41a8-a14a-68b82b7abe28"/>
</p>

The configuration section of the component has the following fields:

* Key: the secret key of your Groq subscription

# OpenAI

The OpenAI component provides access to the models provided by OpenaI. Check out the [video](https://www.youtube.com/watch?v=MMluEH7ciyo&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=7&ab_channel=FANTASIA) for an example.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/5eb9c22c-7e0d-41a8-a14a-68b82b7abe28"/>
</p>

The configuration section of the component has the following fields:

* Key: the secret key of your OpenAI subscription