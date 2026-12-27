#!/bin/bash
set -eu
cd "$(dirname "$0")/models"
mkdir -p onnx voice_styles
printf '%s\n' LICENSE config.json onnx/{duration_predictor.onnx,text_encoder.onnx,tts.json,unicode_indexer.json,vector_estimator.onnx,vocoder.onnx} voice_styles/{M1,M2,M3,M4,M5,F1,F2,F3,F4,F5}.json | xargs -P 5 -I '{}' bash -c 'curl -fLsS --retry 2 --max-time 150 "https://huggingface.co/Supertone/supertonic-3/resolve/3cadd1ee6394adea1bd021217a0e650ede09a323/$1" -o "$1.part" && mv "$1.part" "$1" && echo "$1 done"' _ '{}'
