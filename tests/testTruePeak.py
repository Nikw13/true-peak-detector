import numpy as np
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from truePeakDetector import true_peak_detector, sample_peak

def test_sine_waves():
    """Test with sine waves at different frequencies."""
    print("Test 1: Sine waves at different frequencies")
    print("-" * 60)
    
    fs = 48000
    duration = 0.1
    frequencies = [1000, 2000, 4000, 8000, 12000, 16000]
    oversample_factor = 4
    
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    
    for freq in frequencies:
        x = np.sin(2 * np.pi * freq * t)
        
        sp = sample_peak(x)
        tp, _, _ = true_peak_detector(x, fs, oversample_factor)
        
        print(f"  Freq: {freq:5d} Hz - Sample: {sp:.4f} ({20*np.log10(sp):5.2f} dB) - "
              f"True: {tp:.4f} ({20*np.log10(tp):5.2f} dB) - Diff: {20*np.log10(tp/sp):5.2f} dB")


def test_square_wave():
    """Test with square wave."""
    print("\nTest 2: Square wave")
    print("-" * 60)
    
    fs = 48000
    duration = 0.1
    freq = 1000
    oversample_factor = 4
    
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    x = np.sign(np.sin(2 * np.pi * freq * t))
    
    sp = sample_peak(x)
    tp, idx, time = true_peak_detector(x, fs, oversample_factor)
    
    print(f"  Sample Peak: {sp:.4f} ({20*np.log10(sp):.2f} dB)")
    print(f"  True Peak:   {tp:.4f} ({20*np.log10(tp):.2f} dB) at t={time:.6f} s")
    print(f"  Difference:  {20*np.log10(tp/sp):.2f} dB")


def test_impulse():
    """Test with impulse signal."""
    print("\nTest 3: Impulse signal")
    print("-" * 60)
    
    fs = 48000
    duration = 0.1
    oversample_factor = 4
    
    x = np.zeros(int(fs * duration))
    x[100] = 1.0
    
    sp = sample_peak(x)
    tp, idx, time = true_peak_detector(x, fs, oversample_factor)
    
    print(f"  Sample Peak: {sp:.4f} ({20*np.log10(sp):.2f} dB)")
    print(f"  True Peak:   {tp:.4f} ({20*np.log10(tp):.2f} dB) at t={time:.6f} s")
    print(f"  Difference:  {20*np.log10(tp/sp):.2f} dB")


def test_inter_sample_peak():
    """Test with high frequency (inter-sample peak)."""
    print("\nTest 4: Signal with inter-sample peak (high frequency)")
    print("-" * 60)
    
    fs = 48000
    duration = 0.1
    freq = 18000
    oversample_factor = 4
    
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    x = np.sin(2 * np.pi * freq * t)
    
    sp = sample_peak(x)
    tp, idx, time = true_peak_detector(x, fs, oversample_factor)
    
    print(f"  Frequency: {freq} Hz")
    print(f"  Sample Peak: {sp:.4f} ({20*np.log10(sp):.2f} dB)")
    print(f"  True Peak:   {tp:.4f} ({20*np.log10(tp):.2f} dB) at t={time:.6f} s")
    print(f"  Difference:  {20*np.log10(tp/sp):.2f} dB")


def test_oversample_comparison():
    """Compare different oversampling factors."""
    print("\nTest 5: Comparison of oversampling factors")
    print("-" * 60)
    
    fs = 48000
    duration = 0.01
    freq = 15000
    oversample_factors = [2, 4, 8, 16]
    
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    x = np.sin(2 * np.pi * freq * t)
    
    sp = sample_peak(x)
    print(f"  Sample Peak: {sp:.4f} ({20*np.log10(sp):.2f} dB)")
    
    for factor in oversample_factors:
        tp, _, _ = true_peak_detector(x, fs, factor)
        print(f"  Factor {factor:2d}x: True Peak: {tp:.4f} ({20*np.log10(tp):.2f} dB) - "
              f"Diff: {20*np.log10(tp/sp):.2f} dB")


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("TRUE PEAK DETECTOR TESTS")
    print("=" * 60)
    
    test_sine_waves()
    test_square_wave()
    test_impulse()
    test_inter_sample_peak()
    test_oversample_comparison()
    
    print("\n" + "=" * 60)
    print("ALL TESTS COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
