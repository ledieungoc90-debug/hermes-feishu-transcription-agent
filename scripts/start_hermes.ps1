$ErrorActionPreference = 'Stop'
$env:HERMES_HOME = Join-Path $env:LOCALAPPDATA 'hermes-audio-video-transcription'
$hermes = Join-Path $env:HERMES_HOME 'hermes-agent\venv\Scripts\hermes.exe'
& $hermes -p audio-video-transcription gateway run
