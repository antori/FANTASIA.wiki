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

Installing FANTASIA is a three-step process:

1. **Clone the repository with Git LFS.** A small set of prebuilt binaries lives in LFS (`*.dll`, `*.lib`, `*.a`, `*.so`, `*.dylib`, `*.bin`, routed by `.gitattributes`). Install [Git LFS](https://git-lfs.com/), then run `git lfs install` once per machine **before** cloning. A clone without LFS, or the GitHub "Code → Download ZIP" archive, leaves these files as ~130-byte text pointers instead of real binaries, and the plugin will fail to load. Fix an existing clone with `git lfs pull`.

2. **Run the bootstrap script.** From inside the plugin folder (`Plugins/FANTASIA/FANTASIA`), run:

   * `bootstrap.bat` on Windows
   * `bootstrap.sh` on Linux/macOS

   With no arguments the script fetches everything FANTASIA needs at runtime or build time from the [`runtime-v2.0` GitHub Release](https://github.com/antori82/FANTASIA/releases/tag/runtime-v2.0):

   * the default Whisper model (`Resources/ggml-large-v3-turbo-q5_0.bin`, ~574 MB)
   * the GPU Whisper stack -- `fantasia_whisper_cuda.dll`, the `ggml-*` backends, and the NVIDIA CUDA 13 runtime DLLs (~540 MB, used only if you switch `Backend` to `GPU`)
   * the Win64 build-time static libraries -- aGrUM, gRPC, OpenSSL (~330 MB, only needed if you recompile the plugin from C++)

   The script is idempotent (already-present files are size-checked and skipped), uses only `curl` and `tar` (both built into Windows 10+ and standard on Linux/macOS), and accepts opt-outs if you don't want everything: `--runtime-only` skips the build deps, `--model-only`, `--gpu-only`, and `--deps-only` fetch just one group, and `--force` re-downloads everything.

   For Audio2Face lip-sync (Windows only) there is an additional opt-in:

   * `bootstrap.bat --ace` -- fetch the default groups **plus** NVIDIA's ACE/Audio2Face bundle (`nv-ace-reference-ue57-full.tar.gz`, ~656 MB) and print the manual MetaHuman setup steps.
   * `bootstrap.bat --ace-only` -- fetch just the ACE bundle.

   The ACE bundle lands in `FANTASIA/ACE-UE57-Bundle/` (gitignored, never tracked) and is NVIDIA's `NV_ACE_Reference` plugin recompiled for UE 5.7 with the Audio2Face runtime and models. See [Audio2Face lip-sync (FANTASIAACE)](#audio2face-lip-sync-fantasiaace) below for what to do with it.

   This is a change from earlier 2.0 builds, where these artifacts were tracked in LFS. They moved out of LFS into the Release so that the bandwidth quota for public-repo Releases (much more generous than for LFS) covers the heavy downloads. The end-user experience is the same: clone, run bootstrap, copy into your project.

3. **Copy the plugin into your project.** Copy the `FANTASIA` folder into the `Plugins` folder under your Unreal project's root. If you are not using other project-specific plugins, you may have to create the `Plugins` folder yourself.

If everything goes well, you should see FANTASIA listed as active in the Plugins menu in your Unreal project. Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.

The features that used to require a plugin recompile -- GPU-accelerated Whisper and NVIDIA Audio2Face lip-sync -- no longer do, as of FANTASIA 2.0. See the sections below.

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

If you ran the bootstrap script during installation, the prebuilt GPU stack is already in `Plugins/FANTASIA/FANTASIA/Binaries/Win64/`. To switch to GPU:

1. In your Blueprint or in `DefaultGame.ini`, set the **WhisperSubsystem**'s `Backend` property to **GPU** (see [Automatic Speech Recognition](https://github.com/antori82/FANTASIA/wiki/Automatic-Speech-Recognition#whispersubsystem)).
2. Reopen the editor. That is the entire process -- no plugin rebuild, no separate CUDA Toolkit install, no manual file copy.

If `fantasia_whisper_cuda.dll` is missing or cannot link on the target machine, the subsystem automatically falls back to CPU with a warning, so this is always safe to leave on.

If you skipped the bootstrap or ran it with `--runtime-only` / `--model-only` and now want GPU support, just rerun:

```
bootstrap.bat --gpu-only
```

(or `bootstrap.sh --gpu-only` on Linux/macOS).

### Compatibility and the build-it-yourself fallback

The prebuilt CUDA stack in the `runtime-v2.0` Release targets the NVIDIA CUDA 13 runtime and is kernel-compiled for RTX 40-series (sm_89) GPUs. It will load on other modern NVIDIA GPUs and most cuBLAS-heavy ops will work, but kernel coverage outside sm_89 is limited.

For best results on a different architecture -- or after an NVIDIA CUDA major-version bump -- rebuild the GPU stack locally:

```
build_whisper_cuda.bat --shared
```

This requires the NVIDIA CUDA Toolkit, CMake 3.24+, and Visual Studio 2022 (or the equivalent toolchain on Linux). The output drops into `Binaries/Win64/` in the same layout the bootstrap would have produced, so the `Backend = GPU` switch picks it up unchanged.

## Audio2Face lip-sync (FANTASIAACE)

Audio2Face lip-sync is provided by the optional **FANTASIAACE** companion plugin. The core FANTASIA plugin has no ACE dependency and loads on any system; install FANTASIAACE only when you want lip-sync.

To enable Audio2Face:

1. **Fetch NVIDIA's ACE bundle.** Run `bootstrap.bat --ace` (Windows; ACE/Audio2Face is Win64-only). The script downloads NVIDIA's `NV_ACE_Reference` plugin recompiled for UE 5.7 -- A2F runtime, models, TensorRT, the `.uplugin` -- into `FANTASIA/ACE-UE57-Bundle/NV_ACE_Reference/` and prints the manual MetaHuman setup steps. If you ran `bootstrap.bat` with no flags in step 2 of the install above, run `bootstrap.bat --ace-only` to add just the ACE bundle now.
2. **Move `NV_ACE_Reference` into your project's `Plugins/` folder**, alongside `FANTASIA` and `FANTASIAACE`. (It is intentionally fetched into a staging directory so the user can choose where it lives.)
3. **Install the FANTASIAACE plugin** into your project's `Plugins/` folder, alongside `FANTASIA`. FANTASIAACE hard-depends on both FANTASIA and `NV_ACE_Reference`.
4. **Enable** `FANTASIA`, `FANTASIAACE`, and `NV_ACE_Reference` in your project, add a MetaHuman, and follow the manual setup steps the bootstrap printed.
5. Use the **UACERESTTTSComponent** (from FANTASIAACE) -- or the dedicated **UACEElevenLabsTTSComponent** if you want ElevenLabs + lip-sync in one component -- wherever you want lip-sync.

See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page for details on `UACERESTTTSComponent` and `UACEElevenLabsTTSComponent`.

> **What changed in 2.0**: previously, ACE support was a compile-time flag (`FANTASIA_WITH_ACE`) baked into a single DLL, so enabling lip-sync meant converting your project to C++ and recompiling the plugin against a project that listed ACE. FANTASIA 2.0 makes lip-sync a pluggable extension instead -- install the FANTASIAACE companion plugin and you are done, no rebuild required. Likewise, GPU Whisper is now a drop-in DLL rather than a custom plugin build. This is the "Core plus add-ons" direction the 1.x wiki anticipated.
