# NVidia Audio2Face

The NVidia Audio2Face component allows to connect to a locally running instance of NVidia Audio2Face to stream audio from inside Unreal. The NVidia ACE plugin can, then, be used to stream back synchronized audio and lipsync animations.

## Configuration

<p align="center">
  <img src="https://github.com/user-attachments/assets/bd458999-0476-4a8b-8e40-7c467f2e8bf6"/>
</p>

The configuration section of the component has the following fields:

Player A2FName: the name of the Audio2Face player found in the USD scene controlling the lipsync;
URL: the server URL where Audio2Face is listening (e.g. localhost:50051)

## Functions

### SendAudio

This function will send a Soundwave object to an Audio2Face instance.

Input:

Soundwave: the Soundwave asset to send to Audio2Face