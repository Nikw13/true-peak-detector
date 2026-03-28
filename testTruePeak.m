%TESTTRUEPEAK Test script for True Peak Detector
%   This script tests the true peak detector with various test signals

clear all;
close all;
clc;

fs = 48000;
duration = 0.1;
oversampleFactor = 4;

fprintf('=== True Peak Detector Test ===\n\n');

%% Test 1: Sine wave at different frequencies
fprintf('Test 1: Sine waves at different frequencies\n');
frequencies = [1000, 2000, 4000, 8000, 12000, 16000];

for freq = frequencies
    t = (0:1/fs:duration-1/fs)';
    x = sin(2*pi*freq*t);
    
    samplePeak = max(abs(x));
    [truePeak, ~, ~] = truePeakDetector(x, fs, oversampleFactor);
    
    fprintf('  Freq: %5d Hz - Sample Peak: %.6f (%.2f dB) - True Peak: %.6f (%.2f dB) - Diff: %.2f dB\n', ...
        freq, samplePeak, 20*log10(samplePeak), truePeak, 20*log10(truePeak), 20*log10(truePeak/samplePeak));
end

fprintf('\n');

%% Test 2: Square wave
fprintf('Test 2: Square wave\n');
t = (0:1/fs:duration-1/fs)';
x = square(2*pi*1000*t);

samplePeak = max(abs(x));
[truePeak, trueIdx, trueTime] = truePeakDetector(x, fs, oversampleFactor);

fprintf('  Sample Peak: %.6f (%.2f dB)\n', samplePeak, 20*log10(samplePeak));
fprintf('  True Peak: %.6f (%.2f dB) at t=%.6f s\n', truePeak, 20*log10(truePeak), trueTime);
fprintf('  Difference: %.2f dB\n\n', 20*log10(truePeak/samplePeak));

%% Test 3: Impulse signal
fprintf('Test 3: Impulse signal\n');
x = zeros(fs*duration, 1);
x(100) = 1;

samplePeak = max(abs(x));
[truePeak, trueIdx, trueTime] = truePeakDetector(x, fs, oversampleFactor);

fprintf('  Sample Peak: %.6f (%.2f dB)\n', samplePeak, 20*log10(samplePeak));
fprintf('  True Peak: %.6f (%.2f dB) at t=%.6f s\n', truePeak, 20*log10(truePeak), trueTime);
fprintf('  Difference: %.2f dB\n\n', 20*log10(truePeak/samplePeak));

%% Test 4: Signal with inter-sample peak
fprintf('Test 4: Signal with inter-sample peak (high frequency sine)\n');
freq = 18000;
t = (0:1/fs:duration-1/fs)';
x = sin(2*pi*freq*t);

samplePeak = max(abs(x));
[truePeak, trueIdx, trueTime] = truePeakDetector(x, fs, oversampleFactor);

fprintf('  Frequency: %d Hz\n', freq);
fprintf('  Sample Peak: %.6f (%.2f dB)\n', samplePeak, 20*log10(samplePeak));
fprintf('  True Peak: %.6f (%.2f dB) at t=%.6f s\n', truePeak, 20*log10(truePeak), trueTime);
fprintf('  Difference: %.2f dB\n\n', 20*log10(truePeak/samplePeak));

%% Test 5: Oversampling factor comparison
fprintf('Test 5: Comparison of oversampling factors\n');
freq = 15000;
t = (0:1/fs:duration-1/fs)';
x = sin(2*pi*freq*t);

samplePeak = max(abs(x));
fprintf('  Sample Peak: %.6f (%.2f dB)\n', samplePeak, 20*log10(samplePeak));

for factor = [2, 4, 8, 16]
    [truePeak, ~, ~] = truePeakDetector(x, fs, factor);
    fprintf('  Factor %dx: True Peak: %.6f (%.2f dB) - Diff: %.2f dB\n', ...
        factor, truePeak, 20*log10(truePeak), 20*log10(truePeak/samplePeak));
end

fprintf('\n=== Tests Complete ===\n');
