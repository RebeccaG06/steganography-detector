# steganography-detector
# Steganography Detector

A project implementing LSB and DCT-based steganographic encoders 
and a neural network to detect steganographically altered images.

## Project Structure
- `src/lsb_encoder.py` — LSB steganography encoder/decoder
- `src/dct_encoder.py` — DCT coefficient steganography encoder/decoder
- `notebooks/` — Exploration and experimentation

## Planned Pipeline
1. LSB encoder/decoder
2. DCT coefficient encoder/decoder
3. Dataset preparation (BOSS dataset)
4. CNN-based binary classifier (altered vs. unaltered)

## Dependencies
See `requirements.txt`