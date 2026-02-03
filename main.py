import numpy as np
import time
from radio_core import RadioSource, DSPProcessor, AudioSink

def run_radio():
    target_freq = 107.1e6 
    offset_freq = 250e3
    
    sdr_rate = 2.4e6
    
    rf_decim = 10 
    if_rate = int(sdr_rate / rf_decim)
    
    audio_decim = 5
    audio_rate = int(if_rate / audio_decim)
    
    print(f"[+] Tuning to {target_freq/1e6} MHz")
    print(f"[+] Audio Rate will be: {audio_rate} Hz")

    sdr = RadioSource(center_freq=target_freq - offset_freq, sample_rate=sdr_rate)
    sink = AudioSink(sample_rate=audio_rate)
    
    read_size = 1024 * 100 

    processor = DSPProcessor()

    print("[*] Streaming... (Press Ctrl+C to stop)")
    
    try:
        while True:
            samples = sdr.read_chunk(read_size)
            
            shifted = processor.shift_frequency(samples, -offset_freq, sdr_rate)
            
            if_samples = processor.decimate(shifted, rf_decim, 'rf')
            
            baseband_audio = processor.demodulate_fm(if_samples)
            
            audio_data = processor.decimate(baseband_audio, audio_decim, 'audio')
            
            audio_data = processor.low_pass_filter(audio_data, audio_rate)
            
            audio_data = processor.de_emphasis(audio_data, audio_rate)
            
            audio_data = audio_data * 0.5
            
            sink.write(audio_data)
            
    except KeyboardInterrupt:
        print("\n[!] Stopping...")
    finally:
        sdr.close()
        sink.close()

if __name__ == "__main__":
    run_radio()