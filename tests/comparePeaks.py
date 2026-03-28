import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from truePeakDetector import true_peak_detector, sample_peak


def compare_peaks():
    """Generate comparison plots."""
    fs = 48000
    oversample_factor = 4
    duration = 0.005
    
    freq = 17000
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    x = np.sin(2 * np.pi * freq * t)
    
    sp = sample_peak(x)
    tp, tp_idx, tp_time = true_peak_detector(x, fs, oversample_factor)
    
    x_os = signal.resample_poly(x, oversample_factor, 1)
    t_os = np.linspace(0, duration, len(x_os), endpoint=False)
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle('Sample Peak vs True Peak Comparison', fontsize=14, fontweight='bold')
    
    ax1 = axes[0, 0]
    ax1.plot(t * 1000, x, 'b-', linewidth=1)
    ax1.axhline(y=sp, color='r', linestyle='--', linewidth=2, label=f'Sample Peak: {sp:.4f}')
    ax1.axhline(y=-sp, color='r', linestyle='--', linewidth=2)
    ax1.set_xlabel('Time (ms)')
    ax1.set_ylabel('Amplitude')
    ax1.set_title('Original Signal (Sample Peak)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    ax2 = axes[0, 1]
    ax2.plot(t_os * 1000, x_os, 'b-', linewidth=1)
    ax2.axhline(y=tp, color='g', linestyle='--', linewidth=2, label=f'True Peak: {tp:.4f}')
    ax2.axhline(y=-tp, color='g', linestyle='--', linewidth=2)
    ax2.set_xlabel('Time (ms)')
    ax2.set_ylabel('Amplitude')
    ax2.set_title(f'Oversampled Signal (True Peak) - {oversample_factor}x')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    ax3 = axes[1, 0]
    ax3.stem(t * 1000, x, basefmt=' ', use_line_collection=True, markerfmt='bo', label='Samples')
    ax3.axvline(x=tp_time * 1000, color='r', linestyle='-', linewidth=2, label=f'True Peak at {tp_time*1000:.3f}ms')
    ax3.scatter([tp_time * 1000], [np.sign(x_os[tp_idx * oversample_factor]) * tp], 
                color='r', s=100, zorder=5, label='True Peak')
    ax3.set_xlabel('Time (ms)')
    ax3.set_ylabel('Amplitude')
    ax3.set_title(f'Peak Comparison (Diff: {20*np.log10(tp/sp):.2f} dB)')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    ax4 = axes[1, 1]
    frequencies = np.arange(1000, 20001, 500)
    differences = []
    
    for f in frequencies:
        t_test = np.linspace(0, 0.01, int(fs * 0.01), endpoint=False)
        x_test = np.sin(2 * np.pi * f * t_test)
        sp_test = sample_peak(x_test)
        tp_test, _, _ = true_peak_detector(x_test, fs, oversample_factor)
        differences.append(20 * np.log10(tp_test / sp_test))
    
    ax4.plot(frequencies / 1000, differences, 'b-', linewidth=2)
    ax4.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax4.set_xlabel('Frequency (kHz)')
    ax4.set_ylabel('Difference (dB)')
    ax4.set_title('Sample Peak vs True Peak Difference vs Frequency')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('peak_comparison.png', dpi=150, bbox_inches='tight')
    plt.show()
    
    print("Plot saved to peak_comparison.png")


if __name__ == "__main__":
    compare_peaks()
