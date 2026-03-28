%COMPAREPEAKS Comparison plots for Sample Peak vs True Peak
%   This script generates comparison plots between sample peak and true peak

clear all;
close all;
clc;

fs = 48000;
oversampleFactor = 4;

%% Signal with inter-sample peak
freq = 17000;
duration = 0.005;
t = (0:1/fs:duration-1/fs)';
x = sin(2*pi*freq*t);

samplePeak = max(abs(x));
[truePeak, trueIdx, trueTime] = truePeakDetector(x, fs, oversampleFactor);

x_os = resample(x, oversampleFactor, 1);
t_os = (0:1/(fs*oversampleFactor):duration-1/(fs*oversampleFactor))';

figure('Position', [100, 100, 1200, 800]);

subplot(2, 2, 1);
plot(t*1000, x, 'b-', 'LineWidth', 1);
hold on;
plot([0, duration]*1000, [samplePeak samplePeak], 'r--', 'LineWidth', 2);
plot([0, duration]*1000, [-samplePeak -samplePeak], 'r--', 'LineWidth', 2);
xlabel('Time (ms)');
ylabel('Amplitude');
title('Original Signal (Sample Peak)');
grid on;
legend('Signal', 'Sample Peak');

subplot(2, 2, 2);
plot(t_os*1000, x_os, 'b-', 'LineWidth', 1);
hold on;
plot([0, duration]*1000, [truePeak truePeak], 'g--', 'LineWidth', 2);
plot([0, duration]*1000, [-truePeak -truePeak], 'g--', 'LineWidth', 2);
xlabel('Time (ms)');
ylabel('Amplitude');
title(sprintf('Oversampled Signal (True Peak) - %dx', oversampleFactor));
grid on;
legend('Oversampled', 'True Peak');

subplot(2, 2, 3);
stem(t*1000, x, 'b', 'MarkerSize', 4);
hold on;
plot(trueTime*1000, sign(x_os(trueIdx)) * truePeak, 'ro', 'MarkerSize', 12, 'LineWidth', 2);
xlabel('Time (ms)');
ylabel('Amplitude');
title(sprintf('Peak Comparison (Diff: %.2f dB)', 20*log10(truePeak/samplePeak)));
grid on;
legend('Samples', 'True Peak');

subplot(2, 2, 4);
frequencies = 1000:500:20000;
differences = zeros(length(frequencies), 1);

for i = 1:length(frequencies)
    freq = frequencies(i);
    t = (0:1/fs:0.01-1/fs)';
    x = sin(2*pi*freq*t);
    samplePeak = max(abs(x));
    [truePeak, ~, ~] = truePeakDetector(x, fs, oversampleFactor);
    differences(i) = 20*log10(truePeak/samplePeak);
end

plot(frequencies/1000, differences, 'b-', 'LineWidth', 2);
xlabel('Frequency (kHz)');
ylabel('Difference (dB)');
title('Sample Peak vs True Peak Difference vs Frequency');
grid on;
legend(sprintf('Oversample %dx', oversampleFactor));

saveas(gcf, 'peak_comparison.png');
fprintf('Plots saved to peak_comparison.png\n');
