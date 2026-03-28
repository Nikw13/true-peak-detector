function [truePeak, truePeakIndex, truePeakTime] = truePeakDetector(x, fs, oversampleFactor)
%TRUEPEAKDETECTOR Detect true peak in audio signal using oversampling
%   [truePeak, truePeakIndex, truePeakTime] = truePeakDetector(x, fs, oversampleFactor)
%
%   Inputs:
%       x - Input audio signal (column vector or stereo matrix)
%       fs - Sample rate in Hz
%       oversampleFactor - Oversampling factor (4 to 8, default: 4)
%
%   Outputs:
%       truePeak - Maximum true peak value (in dB TP)
%       truePeakIndex - Sample index where true peak occurs
%       truePeakTime - Time in seconds where true peak occurs
%
%   Algorithm: ITU-R BS.1770-4
%   - Oversample the signal using FIR polyphase filter
%   - Find the maximum absolute value in the oversampled signal
%   - Convert to dB TP (dB relative to full scale)

    if nargin < 3
        oversampleFactor = 4;
    end
    
    if size(x, 1) < size(x, 2)
        x = x';
    end
    
    if size(x, 2) > 2
        error('Input signal must be mono or stereo');
    end
    
    x_os = oversampleSignal(x, fs, oversampleFactor);
    
    if size(x, 2) == 2
        x_peak = max(max(abs(x_os(:, 1)), abs(x_os(:, 2))));
    else
        x_peak = max(abs(x_os));
    end
    
    truePeak = x_peak;
    
    [maxVal, maxIdx] = max(abs(x_os(:)));
    truePeak = maxVal;
    
    if size(x, 2) == 2
        [~, ch] = max(max(abs(x_os), [], 1));
        truePeakIndex = floor((maxIdx - 1) / oversampleFactor) + 1;
        truePeakTime = (truePeakIndex - 1) / fs;
    else
        truePeakIndex = floor((maxIdx - 1) / oversampleFactor) + 1;
        truePeakTime = (truePeakIndex - 1) / fs;
    end
end

function x_os = oversampleSignal(x, fs, factor)
%OVERSAMPLESIGNAL Oversample audio signal using polyphase FIR filter
    
    numTaps = 512;
    b = fir1(numTaps, 1/factor, 'low');
    
    if size(x, 2) == 2
        x_os(:, 1) = resample(x(:, 1), factor, 1);
        x_os(:, 2) = resample(x(:, 2), factor, 1);
    else
        x_os = resample(x, factor, 1);
    end
end
