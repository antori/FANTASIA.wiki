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

FANTASIA is distributed prebuilt — for most users, no compilation is required.

1. **Make sure your project has a `Plugins/` folder.** If it does not, create one at the project root.

2. **Clone FANTASIA and FANTASIAACE into `Plugins/` with Git LFS.** A small set of prebuilt binaries lives in LFS (`*.dll`, `*.lib`, `*.a`, `*.so`, `*.dylib`, `*.bin`, routed by `.gitattributes`). Install [Git LFS](https://git-lfs.com/) and run `git lfs install` once per machine **before** cloning. A clone without LFS, or the GitHub "Code → Download ZIP" archive, leaves these files as ~130-byte text pointers instead of real binaries and the plugin will fail to load. Fix an existing clone with `git lfs pull`.

3. **Run the bootstrap script.** From inside `Plugins/FANTASIA/FANTASIA/`, run:

   * `bootstrap.bat` on Windows
   * `bootstrap.sh` on Linux/macOS

   **By default the script installs everything** needed for a typical interactive MetaHuman, fetched from the [`runtime-v2.0` GitHub Release](https://github.com/antori82/FANTASIA/releases/tag/runtime-v2.0). On Windows, the default pulls:

   * the default Whisper ASR model (`Resources/ggml-large-v3-turbo-q5_0.bin`, ~574 MB)
   * the GPU Whisper stack -- `fantasia_whisper_cuda.dll`, the `ggml-*` backends, and the NVIDIA CUDA 13 runtime DLLs (~540 MB, used when you switch `Backend` to `GPU`)
   * the Win64 build-time static libraries -- aGrUM, gRPC, OpenSSL (~330 MB, only needed if you recompile the plugin from C++)
   * the **NVIDIA ACE A2F runtime** (~656 MB) plus the ready-to-use **"Mark"** (~1.5 GB) and **"James"** (~1.5 GB) sample MetaHuman characters, all recompiled for UE 5.7 (`NV_ACE_Reference`, `NvAudio2FaceMark`, `NvAudio2FaceJames`)

   Because the bootstrap runs from **inside** your project's `Plugins/` tree, the NVIDIA plugins are **placed automatically** next to `FANTASIA` -- no manual move. If a plugin with the same name is already in `Plugins/` (e.g. a Marketplace install of `NV_ACE_Reference`), the bootstrap skips it rather than clobbering it. Pass `--enable-plugins` to also flip the whole FANTASIA stack on in your project's `.uproject` (a `.uproject.bak` is written first). The script is idempotent (already-present files are size-checked and skipped) and uses only `curl` and `tar` (both built into Windows 10+ and standard on Linux/macOS).

4. **Launch Unreal Engine.** The plugins appear in the **Plugins** list -- already enabled if you used `--enable-plugins`, otherwise tick them on in the Plugins panel.

> If you run the bootstrap from a **standalone clone** (not yet inside a project's `Plugins/`), it can't find a `Plugins/` ancestor to install into, so the NVIDIA plugins stay staged in `FANTASIA/NVIDIA-UE57-Bundle/`. Move those three folders into your `Plugins/` yourself and continue.

Check out the [video](https://www.youtube.com/watch?v=157Ff0TReDU&list=PLghj5cIn1M602kQSuGWmvFzw8MEsVyigT&index=2&ab_channel=FANTASIA) for an example.

## Bootstrap opt-out flags

Default behaviour is "install everything". Use these to skip parts:

- `--no-gpu` -- skip the CUDA GPU Whisper stack.
- `--no-deps` -- skip the build-time static libs (Blueprint-only users who never recompile FANTASIA from C++).
- `--no-ace` -- skip the NVIDIA ACE A2F runtime (`NV_ACE_Reference`).
- `--no-mark` / `--no-james` -- skip one sample character.
- `--no-characters` -- skip both Mark and James (keeps the ACE runtime).
- `--no-nvidia` -- skip ACE + Mark + James entirely (use this if you don't want Audio2Face lip-sync).
- `--minimal` -- Whisper model only (no GPU stack, no deps, no NVIDIA components).
- `--enable-plugins` -- after fetching, enable FANTASIA, FANTASIAACE, NV_ACE_Reference, NvAudio2FaceMark, and NvAudio2FaceJames in your project's `.uproject`. A `.uproject.bak` is written first.
- `--force` -- re-download even if files are already present.

> **A note on size**: a default fetch pulls roughly 5 GB of binaries, dominated by the two sample characters (~3 GB combined). If you don't need MetaHuman lip-sync, `bootstrap.bat --no-nvidia` keeps the install under 1.5 GB and copying only the `FANTASIA` folder into your project is enough.

> **DLSS / Streamline** are deliberately **not** bundled -- NVIDIA's RTX SDK license forbids standalone redistribution, and they aren't required for lip-sync. Install them from the Epic Marketplace if you want the rendering-performance boost.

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

If you ran the bootstrap with `--no-gpu` or `--minimal` and now want GPU support, simply rerun `bootstrap.bat` / `bootstrap.sh` -- it will pick up the missing GPU artifacts on the next pass.

### Compatibility and the build-it-yourself fallback

The prebuilt CUDA stack in the `runtime-v2.0` Release targets the NVIDIA CUDA 13 runtime and is kernel-compiled for RTX 40-series (sm_89) GPUs. It will load on other modern NVIDIA GPUs and most cuBLAS-heavy ops will work, but kernel coverage outside sm_89 is limited.

For best results on a different architecture -- or after an NVIDIA CUDA major-version bump -- rebuild the GPU stack locally:

```
build_whisper_cuda.bat --shared
```

This requires the NVIDIA CUDA Toolkit, CMake 3.24+, and Visual Studio 2022 (or the equivalent toolchain on Linux). The output drops into `Binaries/Win64/` in the same layout the bootstrap would have produced, so the `Backend = GPU` switch picks it up unchanged.

## Audio2Face lip-sync (FANTASIAACE)

Audio2Face lip-sync is provided by the optional **FANTASIAACE** companion plugin. The core FANTASIA plugin has no ACE dependency and loads on any system; pull in FANTASIAACE only when you want lip-sync.

If you ran the default `bootstrap.bat`, lip-sync is already set up: the script fetched NVIDIA's `NV_ACE_Reference` (the A2F runtime, models, TensorRT) plus the ready-to-use **Mark** and **James** MetaHuman characters, all recompiled for UE 5.7, and auto-placed them in your project's `Plugins/` folder. If you passed `--enable-plugins`, the stack is also already turned on in your `.uproject`.

If you opted out (`--no-nvidia`, `--no-ace`, or `--minimal`) and now want lip-sync, rerun `bootstrap.bat` without those flags -- the script will fetch the missing artifacts and auto-place them. On a standalone clone, the NVIDIA plugins stage into `FANTASIA/NVIDIA-UE57-Bundle/` instead and the bootstrap prints the manual-move steps.

Once the plugins are in place:

1. **Enable** `FANTASIA`, `FANTASIAACE`, `NV_ACE_Reference`, and one of `NvAudio2FaceMark` / `NvAudio2FaceJames` in your project (or use the `--enable-plugins` shortcut).
2. **Add a MetaHuman.** The bundled `Mark` and `James` characters are ready to use; for your own character, import a MetaHuman via MetaHuman Creator / Fab / Quixel Bridge.
3. Use the **UACERESTTTSComponent** (from FANTASIAACE) -- or the dedicated **UACEElevenLabsTTSComponent** if you want ElevenLabs + lip-sync in one component -- in your character Blueprint.

See the [Animation](https://github.com/antori82/FANTASIA/wiki/Animation) page for details on `UACERESTTTSComponent` and `UACEElevenLabsTTSComponent`.

> The recompiled NVIDIA plugins target UE 5.7 (the official Marketplace build is 5.6 only). They are redistributed in good faith for this non-commercial academic project with all NVIDIA license texts retained -- see `NVIDIA-UE57-Bundle/NV_ACE_Reference/README-FANTASIA-UE5.7-bundle.txt`.

> **What changed in 2.0**: previously, ACE support was a compile-time flag (`FANTASIA_WITH_ACE`) baked into a single DLL, so enabling lip-sync meant converting your project to C++ and recompiling the plugin against a project that listed ACE. FANTASIA 2.0 makes lip-sync a pluggable extension instead -- install the FANTASIAACE companion plugin and you are done, no rebuild required. Likewise, GPU Whisper is now a drop-in DLL rather than a custom plugin build. This is the "Core plus add-ons" direction the 1.x wiki anticipated.
