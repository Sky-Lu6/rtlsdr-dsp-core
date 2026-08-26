# Simple RTL-SDR FM Receiver

A minimal WBFM software-defined radio built on NumPy/SciPy.

## Features

*   **Hardware Support**: RTL-SDR (via `librtlsdr`).
*   **DSP Chain**:
    *   Frequency shifting (mixing).
    *   Stateful FIR Anti-Alias Decimation (RF to IF to Audio).
    *   FM Demodulation (Conjugate multiply).
    *   De-emphasis filter (75µs).
    *   Audio Low-Pass Filter (6th-order Butterworth IIR, 15 kHz).
*   **Audio Output**: Live audio output via `PyAudio`.

## Prerequisites

### Hardware
*   RTL-SDR USB Dongle (RTL2832U)

### Software
*   Python 3.x
*   RTL-SDR Drivers (e.g., `librtlsdr` DLLs on Windows or package on Linux).

## Installation

1.  **Install Python Dependencies:**
    ```bash
    pip install numpy scipy pyrtlsdr pyaudio
    ```

2.  **Driver Setup:**
    *   **Windows**: Ensure `rtlsdr.dll` and `libusb-1.0.dll` are in your system PATH or the project folder.
    *   **Linux**: Install `librtlsdr-dev` and ensure udev rules are configured.

## Usage

1.  **Run the Radio:**
    ```bash
    python main.py
    ```
    *   *Note: Default frequency is set to 107.1 MHz. Edit `main.py` to change `target_freq`.*

2.  **Check Performance:**
    If audio stutters, run the diagnostic tool to benchmark your CPU:
    ```bash
    python diagnose.py
    ```