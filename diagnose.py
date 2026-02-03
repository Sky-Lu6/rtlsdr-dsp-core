import time
import numpy as np
from radio_core import DSPProcessor

def benchmark():
    print("--- DSP Performance Benchmark ---")
    
    # Simulation Parameters
    sdr_rate = 2.4e6
    chunk_size = 1024 * 100  # Same as main.py
    duration_sec = chunk_size / sdr_rate
    
    print(f"[*] Chunk Size: {chunk_size} samples")
    print(f"[*] Audio Duration per Chunk: {duration_sec*1000:.2f} ms")
    
    # Generate random complex noise (simulating I/Q data)
    samples = (np.random.randn(chunk_size) + 1j * np.random.randn(chunk_size)).astype(np.complex64)
    
    processor = DSPProcessor()
    
    iterations = 10
    total_time = 0
    
    print(f"[*] Running {iterations} iterations...")
    
    for i in range(iterations):
        start = time.time()
        
        shifted = processor.shift_frequency(samples, -250e3, sdr_rate)
        
        if_samples = processor.decimate(shifted, 10, 'rf')
        
        baseband = processor.demodulate_fm(if_samples)
        
        audio = processor.decimate(baseband, 5, 'audio')
        
        end = time.time()
        total_time += (end - start)
    
    avg_time = total_time / iterations
    cpu_load = (avg_time / duration_sec) * 100
    
    print(f"\n[=] Average Processing Time: {avg_time*1000:.2f} ms")
    print(f"[=] CPU Load: {cpu_load:.1f}%")
    
    if avg_time > duration_sec:
        print("\n[!] FAIL: Processing is slower than real-time! You will hear stuttering.")
        print("    Suggestion: Reduce sample rate or optimize decimation.")
    elif cpu_load > 80:
        print("\n[!] WARNING: CPU Load is high (>80%). Background tasks might cause glitches.")
    else:
        print("\n[+] PASS: System is fast enough.")

if __name__ == "__main__":
    benchmark()
