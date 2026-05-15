# Introduction

This Wiki documents the features available in the Framework for Advanced Natural Tools and Applications with Social Interactive Agents (FANTASIA), an Unreal Engine 5.7 plugin to support Metahumans with Conversational Artificial Intelligence (AI). The plugin can be used for both simple applications relying entirely on Large Language Models (LLMs) or to explore Linguistically Motivated Conversational AI to build systems that are explainable by design. This is the research that is being conducted at the University of Naples Federico II.

FANTASIA provides components for:

* **Speech Recognition** -- Local ASR via Whisper (whisper.cpp), with optional drop-in CUDA GPU acceleration
* **Large Language Models** -- Unified OpenAI-compatible interface supporting OpenAI, Groq, Ollama, LM Studio, vLLM, plus LangGraph agent conversations
* **Text-to-Speech** -- Generic REST-based TTS with built-in ElevenLabs support
* **Animation** -- Audio2Face lip-sync via the optional FANTASIAACE companion plugin
* **Probabilistic Graphical Models** -- Bayesian Networks and Influence Diagrams via aGrUM
* **Machine Learning** -- SVM classification and regression via LibSVM
* **Logic Programming** -- Embedded SWI-Prolog engine
* **Graph Databases** -- Neo4j integration via native Bolt protocol

# Installation

To install FANTASIA in your Unreal Engine project, copy the `FANTASIA` folder from this repository into the `Plugins` folder under your project's root. If you are not using other project-specific plugins, you may have to create the `Plugins` folder yourself.

If everything goes well, you should see FANTASIA listed as active in the Plugins menu in your Unreal project.

Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.

A plain copy is enough to get every component working out of the box. The two features that used to require a plugin recompile -- GPU-accelerated Whisper and NVIDIA Audio2Face lip-sync -- no longer do, as of FANTASIA 2.0.

## GPU acceleration for Whisper

Whisper transcription runs on the **CPU** by default, using the static-linked build that always ships with FANTASIA. This works on any machine with no setup.

To run transcription on an NVIDIA GPU instead:

1. Make sure the prebuilt CUDA stack is present in `Plugins/FANTASIA/FANTASIA/Binaries/Win64/`. It ships with the plugin -- the key file is `fantasia_whisper_cuda.dll`, accompanied by the `ggml-*.dll` backends and the NVIDIA CUDA runtime DLLs.
2. In your Blueprint or in `DefaultGame.ini`, set the **WhisperSubsystem**'s `Backend` property to **GPU** (see [Automatic Speech Recognition](https://github.com/antori82/FANTASIA/wiki/Automatic-Speech-Recognition#whispersubsystem)).
3. Reopen the editor. That is the entire process -- no plugin rebuild, no separate CUDA Toolkit install, no manual file copy.

If the GPU DLL is missing or cannot link on the target machine, the subsystem automatically falls back to CPU with a warning, so this is always safe to leave on.

> **Compatibility**: the prebuilt CUDA DLLs target the NVIDIA CUDA 13 runtime and are kernel-compiled for RTX 40-series (sm_89) GPUs. They will load on other modern NVIDIA GPUs, but for best results on a different architecture -- or after an NVIDIA CUDA major-version bump -- rebuild them locally with `build_whisper_cuda.bat --shared` (requires the CUDA Toolkit, CMake 3.24+, and Visual Studio 2022).

## Audio2Face lip-sync (FANTASIAACE)

Audio2Face lip-sync is provided by the optional **FANTASIAACE** companion plugin. The core FANTASIA plugin has no ACE dependency and loads on any system; install FANTASIAACE only when you want lip-sync.

To enable Audio2Face:

1. **Install NVIDIA's ACE Reference plugin** ([NV_ACE_Reference](https://developer.nvidia.com/ace)) into your project or engine.
2. **Install the FANTASIAACE plugin** into your project's `Plugins/` folder, alongside `FANTASIA`. FANTASIAACE hard-depends on both FANTASIA and `NV_ACE_Reference`.
3. Use the **UACERESTTTSComponent** (from FANTASIAACE) in place of a plain `RESTTTSComponent` / `ElevenLabsTTSComponent` wherever you want lip-sync.

See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page for details on `UACERESTTTSComponent`.

> **What changed in 2.0**: previously, ACE support was a compile-time flag (`FANTASIA_WITH_ACE`) baked into a single DLL, so enabling lip-sync meant converting your project to C++ and recompiling the plugin against a project that listed ACE. FANTASIA 2.0 makes lip-sync a pluggable extension instead -- install the FANTASIAACE companion plugin and you are done, no rebuild required. Likewise, GPU Whisper is now a drop-in DLL rather than a custom plugin build. This is the "Core plus add-ons" direction the 1.x wiki anticipated.
