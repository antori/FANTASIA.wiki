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

To install FANTASIA in your Unreal Engine project, copy the `FANTASIA` folder from this repository into the `Plugins` folder under your project's root. If you are not using other project-specific plugins, you may have to create the `Plugins` folder yourself.

If everything goes well, you should see FANTASIA listed as active in the Plugins menu in your Unreal project.

Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.

A plain copy is enough to get most components working out of the box, but two important features depend on environment setup and a plugin recompile against your project: **GPU acceleration for Whisper** and **NVIDIA ACE / Audio2Face** integration. Both fall back gracefully — Whisper runs on CPU and Audio2Face calls become no-ops — but if you want them, follow the steps below.

## Preparing the environment

### Whisper (Local ASR)

By default, the Whisper integration compiles with the **CPU backend** of `whisper.cpp`. Setting the WhisperSubsystem's `bUseGPU` property to `true` does **not** enable GPU inference unless the plugin has been built with CUDA support. Without that, FANTASIA silently falls back to CPU.

To enable CUDA-accelerated transcription:

1. **Install the prerequisites**:
   * NVIDIA CUDA Toolkit 12.x (so that the `CUDA_PATH` environment variable is set)
   * CMake 3.24 or newer (must be on `PATH`)
   * Visual Studio 2022 with C++ workload (Windows) — or the equivalent toolchain on Linux
2. **Build whisper.cpp with CUDA**: from inside the plugin folder (`Plugins/FANTASIA/FANTASIA`), run:
   * `build_whisper_cuda.bat` (Windows)
   * `build_whisper_cuda.sh` (Linux)

   The script configures `whisper.cpp` with `GGML_CUDA=ON` and produces static libraries plus the CUDA runtime DLLs needed at run time. The DLLs are copied alongside the libraries so they ship with your packaged build.
3. **Rebuild the FANTASIA plugin** as part of your project. The plugin's `FANTASIA.Build.cs` auto-detects the prebuilt CUDA libraries and links against them; you should see `[FANTASIA-Whisper] Using PREBUILT libraries with CUDA.` in the Output Log during compilation.

If you skip these steps, transcription still works fine — it just runs on the CPU.

### NVIDIA ACE / Audio2Face

The Audio2Face streaming code in `RESTTTSComponent` (the `A2Fpointer`, `EmotionParameters`, `A2FParameters`, and `A2FProvider` properties) compiles only when NVIDIA's official **NV_ACE_Reference** plugin is detectable at build time. If the plugin can't find ACE, those code paths are stripped out (`FANTASIA_WITH_ACE=0`) and the A2F properties have no effect at run time.

Critically, FANTASIA decides this at **plugin compile time**, not at run time. A binary distributed from a machine that had ACE installed will **not** light up Audio2Face on a target machine that doesn't have it, and vice versa. You must compile FANTASIA against a project that already lists ACE.

To enable Audio2Face:

1. **Install NVIDIA's ACE Reference plugin** ([NV_ACE_Reference](https://developer.nvidia.com/ace)) into your project, either by:
   * Copying it as a sibling plugin under your project's `Plugins/` folder (alongside `FANTASIA`), or
   * Enabling it in your `.uproject` file when the plugin is installed engine-wide (e.g. via the Marketplace).
2. **Rebuild the FANTASIA plugin** as part of your project. During compilation you should see `[FANTASIA-ACE] Found NV_ACE_Reference at: ...` in the Output Log; the build will pull in the `ACERuntime` and `ACECore` modules and define `FANTASIA_WITH_ACE=1`. If you instead see `[FANTASIA-ACE] NV_ACE_Reference plugin not found — Audio2Face lipsync features disabled.`, the project still doesn't see ACE.

The standalone `Audio2Face` component that used to live in FANTASIA was removed because NVIDIA now ships its own integration. See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page for context.

### General notes

* Distributing a build from a machine where you set up CUDA and/or ACE produces binaries that bake those choices in. Users of your build don't need the toolchain, but switching the configuration requires recompiling the plugin again on a project that matches the new setup.
* If at any point you change either of the above setups, do a clean rebuild of the plugin (delete `Plugins/FANTASIA/Binaries/` and `Plugins/FANTASIA/Intermediate/`) so that Unreal regenerates the module with the new defines.

> **Looking ahead**: this recompile-against-your-project workflow is a transitional step. A future release will split FANTASIA into a lean **FANTASIA Core** plugin plus separate add-ons (e.g. a Whisper-CUDA add-on, an ACE/Audio2Face add-on, and so on). At that point, opting into GPU acceleration or Audio2Face will become a matter of installing the corresponding add-on plugin — no source rebuild required.
