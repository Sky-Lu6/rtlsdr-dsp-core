# Simple RTL-SDR FM Receiver

A minimal, pure Python implementation of a Wideband FM (WBFM) software-defined radio receiver.

## Features

*   **Hardware Support**: RTL-SDR (via `librtlsdr`).
*   **DSP Chain**:
    *   Frequency shifting (mixing).
    *   Stateful Polyphase Decimation (RF to IF to Audio).
    *   FM Demodulation (Conjugate multiply).
    *   De-emphasis filter (75µs).
    *   Audio Low-Pass Filter (15kHz).
*   **Audio Output**: Real-time audio via `PyAudio`.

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