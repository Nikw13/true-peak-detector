# TRUE PEAK DETECTOR

A professional audio analysis tool implementing the ITU-R BS.1770-5 standard for true peak detection.

## Overview

This project detects "true peaks" in audio signals that may occur between samples due to the sampling process. It uses oversampling to accurately measure peaks that would be missed by traditional sample-by-sample analysis.

## Features

- **True Peak Detection**: Implements ITU-R BS.1770-5 standard
- **Oversampling**: Configurable oversample factors (2x, 4x, 8x, 16x)
- **Multiple Format Support**: WAV, MP3, FLAC
- **Channel Processing**: Mono and Stereo support
- **Professional GUI**: Modern dark-themed interface
- **Export Results**: Detailed analysis reports

## Requirements

- Python 3.8+
- NumPy
- SciPy
- Matplotlib
- Tkinter (included with Python)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### GUI Application

```bash
python src/truePeakGUI.py
```

### Command Line

```bash
python -c "from src.truePeakDetector import *; ..."
```

### Run Tests

```bash
python tests/testTruePeak.py
python tests/comparePeaks.py
```

## Project Structure

```
├── src/
│   ├── truePeakDetector.py   # Core detection algorithms
│   └── truePeakGUI.py        # Graphical user interface
├── tests/
│   ├── testTruePeak.py       # Unit tests
│   └── comparePeaks.py       # Comparison plots
├── docs/
│   └── README.md            # Documentation
├── examples/
│   └── (example audio files)
├── requirements.txt
├── LICENSE
└── README.md
```

## ITU-R BS.1770-5

The International Telecommunication Union (ITU) recommendation BS.1770-5 specifies algorithms for measuring audio programme loudness and true-peak levels.

### True Peak

True peak represents the maximum instantaneous level of the audio signal, accounting for intersample peaks that occur between discrete samples. This is particularly important because:

1. **D/A Conversion**: When converted back to analog, peaks between samples can cause clipping
2. **Broadcast Standards**: Many broadcasters require -1 dBTP or lower
3. **Lossy Compression**: Codecs may introduce peaks above the original sample peaks

### Algorithm

The algorithm uses oversampling (typically 4x) with a low-pass FIR filter to interpolate samples and find the true peak value.

## Output Format

Export results include:

```
TRUE PEAK METRICS (ITU-R BS.1770-5)
-----------------------------------
Maximum True Peak (dBTP):  -0.22 dBTP
Maximum True Peak:         0.975521
Peak Location:            150.694 s (150694 ms)

SAMPLE PEAK METRICS
-----------------------------------
Sample Peak:              0.975220
Sample Peak:             -0.22 dB
```

## License

MIT License

## Author

Nicolas Vacca

## References

- [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770)
- [Wikipedia: ITU-R BS.1770](https://en.wikipedia.org/wiki/ITU-R_BS.1770)
