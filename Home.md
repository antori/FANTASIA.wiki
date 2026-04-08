# Introduction

This Wiki documents the features available in the Framework for Advanced Natural Tools and Applications with Social Interactive Agents (FANTASIA), an Unreal Engine 5.6 plugin to support Metahumans with Conversational Artificial Intelligence (AI). The plugin can be used for both simple applications relying entirely on Large Language Models (LLMs) or to explore Linguistically Motivated Conversational AI to build systems that are explainable by design. This is the research that is being conducted at the University of Naples Federico II.

FANTASIA provides components for:

* **Speech Recognition** -- Local ASR via Whisper (whisper.cpp) with GPU acceleration
* **Natural Language Understanding** -- Intent and entity recognition
* **Large Language Models** -- Unified OpenAI-compatible interface supporting OpenAI, Groq, Ollama, LM Studio, vLLM, plus LangGraph agent conversations
* **Text-to-Speech** -- Generic REST-based TTS with built-in ElevenLabs support and Audio2Face integration
* **Probabilistic Graphical Models** -- Bayesian Networks and Influence Diagrams via aGrUM
* **Machine Learning** -- SVM classification and regression via LibSVM
* **Logic Programming** -- Embedded SWI-Prolog engine
* **Graph Databases** -- Neo4j integration via native Bolt protocol
* **Animation** -- Audio2Face lip-sync via RESTTTSComponent (standalone component removed; use NVidia's official ACE plugin)

# Installation

To install FANTASIA in your Unreal Engine project, simply copy the FANTASIA folder from this repository in the Plugins folder under your project's root. If you are not using other project specific plugins, you may have to create the Plugins folder yourself.

If everything goes well, you should see FANTASIA listed as active in the Plugins menu in your Unreal project.

Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.
