import numpy as np
import scipy.signal
from rtlsdr import RtlSdr
import pyaudio

class RadioSource:
    """
    Interface for the RTL-SDR hardware.
    """
    def __init__(self, center_freq=100.0e6, sample_rate=2.048e6, gain='auto'):
        self.sdr = RtlSdr()
        self.sdr.sample_rate = sample_rate
        self.sdr.center_freq = center_freq
        self.sdr.gain = gain
        
    def read_chunk(self, num_samples):
        # Read raw samples
        samples = self.sdr.read_samples(num_samples)
        # Ensure complex64 for consistent math
        return samples.astype(np.complex64)

    def close(self):
        self.sdr.close()
class DSPProcessor:
    """
    Stateful Signal Processing Core.
    Handles mixing (continuous NCO phase) and FM demodulation (sample carryover across chunks).
    """
    def __init__(self):
        self.phase_accum = 0.0
        self.last_sample = None
        self.deemp_zi = None
        self.filter_states = {}
        self.filter_coeffs = {}
        self.lpf_zi = None
    
    def shift_frequency(self, samples, freq_shift, sample_rate):
        """
        Shifts the frequency of the IQ samples.
        """
        num_samples = len(samples)
        
        phase_inc = 2 * np.pi * freq_shift / sample_rate
        
        t = np.arange(num_samples)
        phases = self.phase_accum + t * phase_inc
        
        mixer = np.exp(1j * phases).astype(np.complex64)
        
        self.phase_accum = (self.phase_accum + num_samples * phase_inc) % (2 * np.pi)
        
        return samples * mixer

    def demodulate_fm(self, samples):
        """
        Demodulate Frequency Modulation (FM).
        """
        if self.last_sample is not None:
            extended = np.concatenate(([self.last_sample], samples))
        else:
            extended = samples
            
        self.last_sample = samples[-1]
        
        demodulated = np.angle(extended[1:] * np.conj(extended[:-1]))
        
        return demodulated.astype(np.float32)

    def de_emphasis(self, samples, sample_rate, tau=75e-6):
        """
        Apply FM De-emphasis IIR filter.
        """
        x = np.exp(-1 / (sample_rate * tau))
        
        b = [1-x]
        a = [1, -x]
        
        if self.deemp_zi is None:
            self.deemp_zi = scipy.signal.lfilter_zi(b, a)
            
        filtered, self.deemp_zi = scipy.signal.lfilter(b, a, samples, zi=self.deemp_zi)
        return filtered.astype(np.float32)

    def low_pass_filter(self, samples, sample_rate, cutoff=15000):
        """
        Apply a Low-Pass Filter (Butterworth) to reduce noise above 15kHz.
        """
        if not hasattr(self, 'lpf_b'):
            nyquist = sample_rate / 2
            norm_cutoff = cutoff / nyquist
            b, a = scipy.signal.butter(6, norm_cutoff, btype='low')
            self.lpf_b = b
            self.lpf_a = a
            self.lpf_zi = scipy.signal.lfilter_zi(b, a)
            
        filtered, self.lpf_zi = scipy.signal.lfilter(self.lpf_b, self.lpf_a, samples, zi=self.lpf_zi)
        return filtered.astype(np.float32)

    def decimate(self, samples, decimation_factor, stage_id):
        """
        Downsample the signal using a stateful FIR filter.
        """
        if stage_id not in self.filter_coeffs:
            numtaps = 41
            self.filter_coeffs[stage_id] = scipy.signal.firwin(numtaps, 1.0 / decimation_factor)
            self.filter_states[stage_id] = scipy.signal.lfilter_zi(self.filter_coeffs[stage_id], [1.0])

        b = self.filter_coeffs[stage_id]
        zi = self.filter_states[stage_id]

        filtered, self.filter_states[stage_id] = scipy.signal.lfilter(b, [1.0], samples, zi=zi)

        return filtered[::decimation_factor]
    
class AudioSink:
    """
    Interface for the System Sound Card.
    """
    def __init__(self, sample_rate):
        self.pa = pyaudio.PyAudio()
        self.rate = int(sample_rate)
        
        self.stream = self.pa.open(
            format=pyaudio.paFloat32,
            channels=1,
            rate=self.rate,
            output=True,
            frames_per_buffer=1024
        )
        
    def write(self, data):
        self.stream.write(data.tobytes())
        
    def close(self):
        self.stream.stop_stream()
        self.stream.close()
        self.pa.terminate()    