# NVidia Audio2Face

The NVidia Audio2Face component allows to connect to a locally running instance of NVidia Audio2Face to stream audio from inside Unreal. The NVidia ACE plugin can, then, be used to stream back synchronized audio and lipsync animations.

> **Note**: Audio2Face integration is also available directly through the **RESTTTSComponent** (see [Text To Speech](https://github.com/antori82/FANTASIA/wiki/Text-To-Speech#rest-tts-generic)), which can stream synthesized audio to Audio2Face during TTS synthesis for seamless lip-sync animation.

## Configuration

<p align="center">
  <img src="images/audio2face_config.png"/>
</p>

The configuration section of the component has the following fields:

Player A2FName: the name of the Audio2Face player found in the USD scene controlling the lipsync;
URL: the server URL where Audio2Face is listening (e.g. localhost:50051)

## Functions

<p align="center">
  <img src="images/audio2face_functions.png"/>
</p>

### SendAudio

This function will send a Soundwave object to an Audio2Face instance.

Input:

Soundwave: the Soundwave asset to send to Audio2Face