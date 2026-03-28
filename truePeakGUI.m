function varargout = truePeakGUI(varargin)
%TRUEPEAKGUI True Peak Detector GUI
%   Graphical interface for detecting true peaks in audio signals
%   using oversampling according to ITU-R BS.1770-4

gui_Singleton = 1;
gui_State = struct('gui_Name',       mfilename, ...
                   'gui_Singleton',  gui_Singleton, ...
                   'gui_OpeningFcn', @truePeakGUI_OpeningFcn, ...
                   'gui_OutputFcn',  @truePeakGUI_OutputFcn, ...
                   'gui_LayoutFcn',  @truePeakGUI_LayoutFcn, ...
                   'gui_Callback',   []);
if nargin && ischar(varargin{1})
    gui_State.gui_Callback = str2func(varargin{1});
end

if nargout
    [varargout{1:nargout}] = gui_mainfcn(gui_State, varargin{:});
else
    gui_mainfcn(gui_State, varargin{:});
end


function truePeakGUI_OpeningFcn(hObject, eventdata, handles, varargin)
handles.output = hObject;

fig = hObject;
fig.Color = [0.95 0.95 0.95];

titleFont = 14;
labelFont = 10;
btnFont = 10;

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', titleFont, 'FontWeight', 'bold', ...
    'String', 'True Peak Detector (ITU-R BS.1770-4)', ...
    'Units', 'normalized', 'Position', [0.25 0.93 0.5 0.05], 'HorizontalAlignment', 'center');

%% File Input Section
uicontrol('Parent', fig, 'Style', 'frame', 'BackgroundColor', [1 1 1], ...
    'Units', 'normalized', 'Position', [0.02 0.75 0.45 0.17]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', labelFont, 'FontWeight', 'bold', ...
    'String', 'Audio File', 'Units', 'normalized', 'Position', [0.03 0.88 0.2 0.03]);

handles.editFilePath = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.03 0.85 0.35 0.04], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

handles.btnLoadFile = uicontrol('Parent', fig, 'Style', 'pushbutton', 'FontSize', btnFont, ...
    'String', 'Load File', 'Units', 'normalized', 'Position', [0.03 0.79 0.15 0.04], ...
    'Callback', @btnLoadFile_Callback);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Sample Rate:', 'Units', 'normalized', 'Position', [0.2 0.82 0.12 0.03]);

handles.editSampleRate = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.32 0.82 0.1 0.03], ...
    'BackgroundColor', 'white', 'String', '48000', 'Enable', 'inactive');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Channels:', 'Units', 'normalized', 'Position', [0.2 0.79 0.12 0.03]);

handles.editChannels = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.32 0.79 0.1 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Duration:', 'Units', 'normalized', 'Position', [0.2 0.76 0.12 0.03]);

handles.editDuration = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.32 0.76 0.1 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

%% Test Signal Section
uicontrol('Parent', fig, 'Style', 'frame', 'BackgroundColor', [1 1 1], ...
    'Units', 'normalized', 'Position', [0.02 0.53 0.45 0.2]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', labelFont, 'FontWeight', 'bold', ...
    'String', 'Test Signal Generator', 'Units', 'normalized', 'Position', [0.03 0.69 0.3 0.03]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Signal Type:', 'Units', 'normalized', 'Position', [0.03 0.65 0.15 0.03]);

handles.popupTestSignal = uicontrol('Parent', fig, 'Style', 'popupmenu', ...
    'Units', 'normalized', 'Position', [0.03 0.61 0.2 0.04], ...
    'String', {'Sine Wave', 'Square Wave', 'High Frequency', 'Impulse', 'White Noise'});

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Frequency (Hz):', 'Units', 'normalized', 'Position', [0.25 0.65 0.15 0.03]);

handles.editFrequency = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.25 0.61 0.1 0.04], ...
    'BackgroundColor', 'white', 'String', '1000');

handles.btnGenerateTest = uicontrol('Parent', fig, 'Style', 'pushbutton', 'FontSize', btnFont, ...
    'String', 'Generate', 'Units', 'normalized', 'Position', [0.37 0.61 0.1 0.04], ...
    'Callback', @btnGenerateTest_Callback);

%% Analysis Section
uicontrol('Parent', fig, 'Style', 'frame', 'BackgroundColor', [1 1 1], ...
    'Units', 'normalized', 'Position', [0.02 0.28 0.45 0.23]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', labelFont, 'FontWeight', 'bold', ...
    'String', 'Analysis Parameters', 'Units', 'normalized', 'Position', [0.03 0.47 0.3 0.03]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Oversample Factor:', 'Units', 'normalized', 'Position', [0.03 0.42 0.2 0.03]);

handles.popupOversample = uicontrol('Parent', fig, 'Style', 'popupmenu', ...
    'Units', 'normalized', 'Position', [0.03 0.38 0.15 0.04], ...
    'String', {'4x', '8x', '2x', '16x'}, 'UserData', 4);
set(handles.popupOversample, 'Value', 1);

handles.btnAnalyze = uicontrol('Parent', fig, 'Style', 'pushbutton', 'FontSize', btnFont, 'FontWeight', 'bold', ...
    'String', 'ANALYZE', 'Units', 'normalized', 'Position', [0.03 0.3 0.2 0.06], ...
    'BackgroundColor', [0.2 0.6 0.2], 'ForegroundColor', 'white', ...
    'Callback', @btnAnalyze_Callback);

handles.btnExportResults = uicontrol('Parent', fig, 'Style', 'pushbutton', 'FontSize', btnFont, ...
    'String', 'Export Results', 'Units', 'normalized', 'Position', [0.25 0.3 0.18 0.04], ...
    'Callback', @btnExportResults_Callback);

handles.btnClear = uicontrol('Parent', fig, 'Style', 'pushbutton', 'FontSize', btnFont, ...
    'String', 'Clear', 'Units', 'normalized', 'Position', [0.25 0.35 0.18 0.04], ...
    'Callback', @btnClear_Callback);

%% Results Section
uicontrol('Parent', fig, 'Style', 'frame', 'BackgroundColor', [1 1 1], ...
    'Units', 'normalized', 'Position', [0.02 0.02 0.45 0.24]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', labelFont, 'FontWeight', 'bold', ...
    'String', 'Results', 'Units', 'normalized', 'Position', [0.03 0.23 0.2 0.03]);

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'Sample Peak:', 'Units', 'normalized', 'Position', [0.03 0.19 0.18 0.03]);

handles.editSamplePeak = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.22 0.19 0.15 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

handles.editSamplePeak_dB = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.38 0.19 0.1 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'True Peak:', 'Units', 'normalized', 'Position', [0.03 0.15 0.18 0.03]);

handles.editTruePeak = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.22 0.15 0.15 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

handles.editTruePeak_dB = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.38 0.15 0.1 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, 'FontWeight', 'bold', ...
    'String', 'Difference:', 'Units', 'normalized', 'Position', [0.03 0.11 0.18 0.03]);

handles.editDifference = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.22 0.11 0.15 0.03], ...
    'BackgroundColor', 'yellow', 'Enable', 'inactive', 'FontWeight', 'bold');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'True Peak Time:', 'Units', 'normalized', 'Position', [0.03 0.07 0.18 0.03]);

handles.editTruePeakTime = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.22 0.07 0.15 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

uicontrol('Parent', fig, 'Style', 'text', 'FontSize', 9, ...
    'String', 'True Peak Sample:', 'Units', 'normalized', 'Position', [0.03 0.03 0.18 0.03]);

handles.editTruePeakSample = uicontrol('Parent', fig, 'Style', 'edit', ...
    'Units', 'normalized', 'Position', [0.22 0.03 0.15 0.03], ...
    'BackgroundColor', 'white', 'Enable', 'inactive');

%% Plot Section
uicontrol('Parent', fig, 'Style', 'frame', 'BackgroundColor', [1 1 1], ...
    'Units', 'normalized', 'Position', [0.48 0.52 0.5 0.46]);

handles.axesWaveform = axes('Parent', fig, ...
    'Units', 'normalized', 'Position', [0.5 0.54 0.46 0.42]);
title(handles.axesWaveform, 'Waveform');
xlabel(handles.axesWaveform, 'Time (ms)');
ylabel(handles.axesWaveform, 'Amplitude');
grid(handles.axesWaveform, 'on');

handles.axesSpectrum = axes('Parent', fig, ...
    'Units', 'normalized', 'Position', [0.5 0.02 0.46 0.42]);
title(handles.axesSpectrum, 'Spectrum');
xlabel(handles.axesSpectrum, 'Frequency (kHz)');
ylabel(handles.axesSpectrum, 'Magnitude');
grid(handles.axesSpectrum, 'on');

handles.audioData = [];
handles.fs = [];
handles.results = [];

guidata(hObject, handles);


function varargout = truePeakGUI_OutputFcn(hObject, eventdata, handles)
varargout{1} = handles.output;


function truePeakGUI_LayoutFcn(pixelParams)
fig = figure('Color', [0.95 0.95 0.95], ...
    'Position', pixelParams.figPosition, ...
    'Resize', 'off', ...
    'NumberTitle', 'off', ...
    'Name', 'True Peak Detector');


function btnLoadFile_Callback(hObject, eventdata, handles)
[filename, pathname] = uigetfile({'*.wav;*.mp3;*.flac', 'Audio Files (*.wav, *.mp3, *.flac)'}, ...
    'Select Audio File');

if isequal(filename, 0)
    return;
end

fullpath = fullfile(pathname, filename);
try
    [y, fs] = audioread(fullpath);
    set(handles.editFilePath, 'String', fullpath);
    set(handles.editSampleRate, 'String', num2str(fs));
    set(handles.editChannels, 'String', num2str(size(y, 2)));
    set(handles.editDuration, 'String', sprintf('%.2f s', length(y)/fs));
    
    handles.audioData = y;
    handles.fs = fs;
    guidata(hObject, handles);
    
    msgbox('File loaded successfully!', 'Success', 'help');
catch err
    errordlg(['Error loading file: ' err.message], 'Error');
end


function btnAnalyze_Callback(hObject, eventdata, handles)
if ~isfield(handles, 'audioData') || isempty(handles.audioData)
    errordlg('Please load an audio file or generate a test signal first.', 'Error');
    return;
end

y = handles.audioData;
fs = handles.fs;

oversampleStr = get(handles.popupOversample, 'String');
oversampleVal = get(handles.popupOversample, 'Value');
oversampleFactors = [4, 8, 2, 16];
oversampleFactor = oversampleFactors(oversampleVal);

set(handles.btnAnalyze, 'Enable', 'off');
drawnow;

try
    samplePeak = max(abs(y(:)));
    samplePeak_dB = 20*log10(samplePeak);
    
    [truePeak, truePeakIdx, truePeakTime] = truePeakDetector(y, fs, oversampleFactor);
    truePeak_dB = 20*log10(truePeak);
    
    diff_dB = truePeak_dB - samplePeak_dB;
    
    set(handles.editSamplePeak, 'String', sprintf('%.4f', samplePeak));
    set(handles.editSamplePeak_dB, 'String', sprintf('%.2f dB', samplePeak_dB));
    set(handles.editTruePeak, 'String', sprintf('%.4f', truePeak));
    set(handles.editTruePeak_dB, 'String', sprintf('%.2f dB', truePeak_dB));
    set(handles.editDifference, 'String', sprintf('%.2f dB', diff_dB));
    set(handles.editTruePeakTime, 'String', sprintf('%.6f s', truePeakTime));
    set(handles.editTruePeakSample, 'String', num2str(truePeakIdx));
    
    axes(handles.axesWaveform);
    t = (0:length(y)-1)/fs*1000;
    if length(y) > fs
        plot(t(1:fs), y(1:fs));
    else
        plot(t, y);
    end
    xlabel('Time (ms)');
    ylabel('Amplitude');
    title('Audio Waveform');
    grid on;
    
    axes(handles.axesSpectrum);
    if size(y, 2) == 2
        y_plot = mean(y, 2);
    else
        y_plot = y;
    end
    N = length(y_plot);
    f = (0:N-1)*fs/N;
    Y = fft(y_plot);
    Y_mag = abs(Y)/N;
    Y_mag = Y_mag(1:N/2+1);
    f_plot = f(1:N/2+1);
    semilogy(f_plot/1000, Y_mag, 'b');
    xlabel('Frequency (kHz)');
    ylabel('Magnitude');
    title('Frequency Spectrum');
    grid on;
    
    handles.results = struct('samplePeak', samplePeak, 'truePeak', truePeak, ...
        'samplePeak_dB', samplePeak_dB, 'truePeak_dB', truePeak_dB, ...
        'diff_dB', diff_dB, 'truePeakTime', truePeakTime, 'truePeakIdx', truePeakIdx);
    guidata(hObject, handles);
    
catch err
    set(handles.btnAnalyze, 'Enable', 'on');
    errordlg(['Error analyzing: ' err.message], 'Error');
    return;
end

set(handles.btnAnalyze, 'Enable', 'on');


function btnGenerateTest_Callback(hObject, eventdata, handles)
testSignalStr = get(handles.popupTestSignal, 'String');
testSignalVal = get(handles.popupTestSignal, 'Value');
testType = testSignalStr{testSignalVal};

fs = str2double(get(handles.editSampleRate, 'String'));
if isnan(fs)
    fs = 48000;
end

duration = 0.1;
t = (0:1/fs:duration-1/fs)';

switch testType
    case 'Sine Wave'
        freq = str2double(get(handles.editFrequency, 'String'));
        if isnan(freq)
            freq = 1000;
        end
        y = sin(2*pi*freq*t);
        signalName = sprintf('Sine %d Hz', freq);
        
    case 'Square Wave'
        freq = str2double(get(handles.editFrequency, 'String'));
        if isnan(freq)
            freq = 1000;
        end
        y = square(2*pi*freq*t);
        signalName = sprintf('Square %d Hz', freq);
        
    case 'High Frequency'
        y = sin(2*pi*17000*t);
        signalName = 'High Freq (17 kHz)';
        
    case 'Impulse'
        y = zeros(length(t), 1);
        y(10) = 1;
        signalName = 'Impulse';
        
    case 'White Noise'
        y = rand(length(t), 1) * 2 - 1;
        signalName = 'White Noise';
        
    otherwise
        y = sin(2*pi*1000*t);
        signalName = 'Sine 1 kHz';
end

handles.audioData = y;
handles.fs = fs;
guidata(hObject, handles);

set(handles.editFilePath, 'String', ['Generated: ' signalName]);
set(handles.editChannels, 'String', '1');
set(handles.editDuration, 'String', sprintf('%.2f s', duration));

axes(handles.axesWaveform);
plot(t*1000, y);
xlabel('Time (ms)');
ylabel('Amplitude');
title(signalName);
grid on;

axes(handles.axesSpectrum);
N = length(y);
f = (0:N-1)*fs/N;
Y = fft(y);
Y_mag = abs(Y)/N;
Y_mag = Y_mag(1:N/2+1);
f_plot = f(1:N/2+1);
semilogy(f_plot/1000, Y_mag, 'b');
xlabel('Frequency (kHz)');
ylabel('Magnitude');
title('Frequency Spectrum');
grid on;

msgbox(['Test signal generated: ' signalName], 'Success', 'help');


function btnExportResults_Callback(hObject, eventdata, handles)
if ~isfield(handles, 'results') || isempty(handles.results)
    errordlg('No results to export. Run analysis first.', 'Error');
    return;
end

[filename, pathname] = uiputfile({'*.txt', 'Text Files (*.txt)'}, ...
    'Save Results');

if isequal(filename, 0)
    return;
end

fullpath = fullfile(pathname, filename);

fid = fopen(fullpath, 'w');
fprintf(fid, 'True Peak Detector Results\n');
fprintf(fid, '==========================\n\n');
fprintf(fid, 'Sample Peak: %.6f\n', handles.results.samplePeak);
fprintf(fid, 'Sample Peak: %.2f dB\n', handles.results.samplePeak_dB);
fprintf(fid, 'True Peak: %.6f\n', handles.results.truePeak);
fprintf(fid, 'True Peak: %.2f dB\n', handles.results.truePeak_dB);
fprintf(fid, 'Difference: %.2f dB\n', handles.results.diff_dB);
fprintf(fid, 'True Peak Time: %.6f s\n', handles.results.truePeakTime);
fprintf(fid, 'True Peak Sample: %d\n', handles.results.truePeakIdx);
fclose(fid);

msgbox('Results exported successfully!', 'Success', 'help');


function btnClear_Callback(hObject, eventdata, handles)
handles.audioData = [];
handles.fs = [];
handles.results = [];

set(handles.editFilePath, 'String', '');
set(handles.editSampleRate, 'String', '48000');
set(handles.editChannels, 'String', '');
set(handles.editDuration, 'String', '');
set(handles.editSamplePeak, 'String', '');
set(handles.editSamplePeak_dB, 'String', '');
set(handles.editTruePeak, 'String', '');
set(handles.editTruePeak_dB, 'String', '');
set(handles.editDifference, 'String', '');
set(handles.editTruePeakTime, 'String', '');
set(handles.editTruePeakSample, 'String', '');

axes(handles.axesWaveform);
title('Waveform');
axes(handles.axesSpectrum);
title('Spectrum');

guidata(hObject, handles);
