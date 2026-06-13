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

> **⚠️ Git LFS required.** FANTASIA stores its prebuilt binaries -- the Win64 plugin DLLs, third-party static libraries, and the optional GPU Whisper stack -- in [Git LFS](https://git-lfs.com/) (routed by `.gitattributes` for `*.dll`, `*.lib`, `*.so`, `*.a`, `*.dylib`, `*.bin`, etc.). Install `git lfs` **before** cloning, and run `git lfs install` once per machine. If you cloned without LFS or downloaded the GitHub "Code → Download ZIP" archive, the files under `Binaries/Win64/` and `ThirdParty/` will be ~130-byte text pointers instead of real binaries and the plugin will fail to load. Fix an existing clone with `git lfs pull`; otherwise re-clone with LFS enabled.

To install FANTASIA in your Unreal Engine project, copy the `FANTASIA` folder from this repository into the `Plugins` folder under your project's root. If you are not using other project-specific plugins, you may have to create the `Plugins` folder yourself.

If everything goes well, you should see FANTASIA listed as active in the Plugins menu in your Unreal project.

Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.

A plain copy is enough to get every component working out of the box. The two features that used to require a plugin recompile -- GPU-accelerated Whisper and NVIDIA Audio2Face lip-sync -- no longer do, as of FANTASIA 2.0.

## Engine compatibility

When you open a project after dropping FANTASIA into `Plugins/`, Unreal may report:

> The following modules are missing or built with a different engine version: FANTASIA. Would you like to rebuild them now?

This can appear **even when your engine is nominally the same version** (e.g. both say "5.6"). Here's why, and what to do.

### What Unreal actually checks

Unreal does **not** compare the version string (`5.6.0`) shown in the launcher. Each prebuilt module ships with a `Binaries/Win64/UnrealEditor.modules` file containing a `BuildId`. That `BuildId` is the **`CompatibleChangelist`** of the exact engine build FANTASIA was compiled against (found in `Engine/Build/Build.version`). When the editor loads the plugin, it compares that stored `BuildId` against **your** engine's `CompatibleChangelist`. If they differ, you get the message above -- the word "version" is misleading; it's really a changelist-level check.

### What this means in practice

- **Patch updates within a minor version are fine.** A plugin built for 5.6 loads on 5.6.0, 5.6.1, 5.6.2, ... from the Epic Launcher, because Epic keeps `CompatibleChangelist` frozen across hotfixes. You do **not** need a fresh download for every patch.

- **Each minor version needs its matching FANTASIA build.** 5.6 and 5.7 have different `CompatibleChangelist` values, so a 5.6 plugin will not load in 5.7 and vice-versa. Use the repository branch that matches your engine's minor version:

  | Unreal Engine minor | FANTASIA branch |
  | --- | --- |
  | 5.7 | `Development` (until promoted to `main`) |
  | 5.6 | `main` |
  | 5.5 | `5.5` |
  | 5.3 | `5.3` |
  | 5.2, 5.0, 4.27, 4.26 | the correspondingly-named branch |

- **Epic Launcher engines and source builds differ.** Each source-built UE engine has its own `CompatibleChangelist`, distinct from the Launcher release, so the prebuilt DLL can't load -- you'll rebuild the plugin against your source engine and the IDs match by construction.

### How to fix it

1. **Confirm your engine build.** Open `.../Engine/Build/Build.version` and note `CompatibleChangelist`. Compare it to the `BuildId` in the FANTASIA plugin's `Binaries/Win64/UnrealEditor.modules`. If they differ, that's the cause.

2. **Install the matching engine.** The simplest fix: use the same minor version of Unreal **from the Epic Launcher** as the FANTASIA branch you downloaded.

3. **If you have a C++ toolchain** (Visual Studio with the C++ workload), you can simply click **"Yes"** at the rebuild prompt -- Unreal will recompile FANTASIA against your engine and the IDs then match by construction. This is the expected path for source-built engines. After the rebuild, the regenerated `UnrealEditor.modules` matches your engine, so you can copy that `Binaries/` folder to other projects on the same engine without rebuilding again.

4. **If you do not have a compiler** (Blueprint-only project), do **not** click "Yes" -- the rebuild will fail and the plugin won't load. Instead, download the FANTASIA branch built for your exact Unreal minor version, and use a matching Unreal install from the Epic Launcher.

### Quick reference

| Situation | Prebuilt DLL loads? |
| --- | --- |
| Same minor, different patch (5.6.0 ↔ 5.6.1, Launcher) | ✅ Yes |
| Different minor (5.6 ↔ 5.7) | ❌ No -- switch FANTASIA branch |
| Source-built engine | ❌ No -- rebuild required |
| Rare ABI-breaking hotfix within a minor | ❌ No -- update FANTASIA |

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
