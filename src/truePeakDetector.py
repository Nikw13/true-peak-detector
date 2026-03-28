"""
Detector de Pico Verdadero - Algoritmo Central
==============================================

Este módulo implementa el algoritmo de detección de pico verdadero basado en 
el estándar internacional ITU-R BS.1770-5 para la medición de nivel de audio.

El algoritmo utiliza sobremuestreo (oversampling) para detectar picos que ocurren
entre las muestras discretas del audio, lo cual es esencial para una medición
precisa del pico en sistemas de audio digital.

Autor: Nicolas Vacca
Licencia: MIT
"""

import numpy as np
from scipy import signal
from scipy.io import wavfile


def true_peak_detector(x, fs, oversample_factor=4):
    """
    Detecta el pico verdadero en una señal de audio usando sobremuestreo.
    
    El pico verdadero es el nivel máximo instantáneo de la señal de audio,
    teniendo en cuenta los picos entre muestras. Esto se mide sobremuestreando
    la señal para interpolar valores entre las muestras originales.
    
    Parámetros:
    -----------
    x : numpy.ndarray
        Señal de audio de entrada. Puede ser mono (1D) o stereo (2D).
    fs : float
        Frecuencia de muestreo en Hz (ej: 44100, 48000)
    oversample_factor : int
        Factor de sobremuestreo. Valores comunes: 2, 4, 8, 16.
        Valores más altos = más preciso pero más lento.
    
    Retorna:
    --------
    tuple: (pico_verdadero, indice_pico, tiempo_pico)
        - pico_verdadero: Amplitud máxima del pico (lineal, 0-1)
        - indice_pico: Índice de la muestra en la señal original
        - tiempo_pico: Posición del pico en segundos
    
    Ejemplo:
    --------
    >>> import numpy as np
    >>> from truePeakDetector import true_peak_detector
    >>> fs = 48000
    >>> t = np.linspace(0, 0.1, int(fs * 0.1))
    >>> x = np.sin(2 * np.pi * 17000 * t)  # Seno de 17kHz
    >>> pico, idx, tiempo = true_peak_detector(x, fs, 4)
    >>> print(f"Pico Verdadero: {pico:.4f}")
    """
    
    # Convertir entrada a array numpy para procesamiento
    x = np.asarray(x)
    
    # Validar: ITU-R BS.1770-5 solo soporta mono y stereo
    if x.ndim == 2 and x.shape[1] > 2:
        raise ValueError('La señal debe ser mono o stereo (máximo 2 canales)')
    
    # Procesar stereo (2 canales) - analizar cada canal por separado
    if x.ndim == 2:
        canales = x.shape[1]
        picos_verdaderos = []
        indices_verdaderos = []
        
        # Analizar cada canal independientemente
        for ch in range(canales):
            datos_canal = x[:, ch]
            canal_os = sobremuestrear_senal(datos_canal, fs, oversample_factor)
            indice_max = np.argmax(np.abs(canal_os))
            picos_verdaderos.append(np.abs(canal_os[indice_max]))
            indices_verdaderos.append(indice_max)
        
        # Encontrar el canal con el pico más alto
        canal_max = np.argmax(picos_verdaderos)
        pico_verdadero = picos_verdaderos[canal_max]
        indice_max = indices_verdaderos[canal_max]
        
        # Calcular posición en la señal original
        indice_pico = int(indice_max // oversample_factor) + 1
        tiempo_pico = (indice_pico - 1) / fs
    else:
        # Procesamiento mono
        x_mono = x.flatten()
        
        # Sobremuestrear para encontrar pico verdadero
        x_os = sobremuestrear_senal(x_mono, fs, oversample_factor)
        
        # Encontrar valor máximo absoluto en la señal sobremuestreada
        indice_max = np.argmax(np.abs(x_os))
        pico_verdadero = np.abs(x_os[indice_max])
        
        # Mapear de vuelta a la posición de la señal original
        indice_pico = int(indice_max // oversample_factor) + 1
        tiempo_pico = (indice_pico - 1) / fs
    
    return pico_verdadero, indice_pico, tiempo_pico


def sobremuestrear_senal(x, fs, factor):
    """
    Sobremuestrea una señal de audio usando filtro FIR polifásico.
    
    Esta función incrementa la tasa de muestreo insertando ceros y luego
    aplicando un filtro pasa bajo FIR. Esto nos permite encontrar picos
    que ocurren entre los puntos de muestra originales.
    
    Parámetros:
    -----------
    x : numpy.ndarray
        Señal de audio de entrada (mono)
    fs : float
        Frecuencia de muestreo original en Hz
    factor : int
        Factor de sobremuestreo (2, 4, 8, o 16)
    
    Retorna:
    --------
    numpy.ndarray: Señal sobremuestreada con 'factor' veces más muestras
    """
    
    # Calcular parámetros del filtro
    # Más taps = mejor respuesta del filtro pero más lento
    num_taps = 256 * factor + 1
    
    # Frecuencia de corte: permite señal hasta 95% de Nyquist
    # Esto proporciona buen equilibrio entre precisión y aliasing
    cutoff = 0.95 / factor
    
    # Diseñar filtro FIR pasa bajo con ventana Hann
    # La ventana Hann reduce el ringing comparado con la rectangular
    b = signal.firwin(num_taps, cutoff, window='hann')
    
    # Realizar remuestreo racional: subir por 'factor', luego bajar por 1
    # Esto efectivamente sobremuestrea la señal
    x_os = signal.resample_poly(x, factor, 1, window=b)
    
    return x_os


def sample_peak(x):
    """
    Calcula el pico de muestra (método tradicional).
    
    Este es el método simple de valor máximo absoluto que la mayoría
    del software de audio usa. Solo verifica los puntos de muestra reales,
    perdiendo picos que ocurren entre muestras.
    
    Parámetros:
    -----------
    x : numpy.ndarray
        Señal de audio
    
    Retorna:
    --------
    float: Amplitud máxima absoluta (lineal, 0-1)
    """
    return np.max(np.abs(x))


def load_audio(filepath):
    """
    Carga un archivo de audio y retorna muestras normalizadas.
    
    Soporta formato WAV con varias profundidades de bits. Retorna
    valores normalizados en rango [-1, 1].
    
    Parámetros:
    -----------
    filepath : str
        Ruta al archivo de audio
    
    Retorna:
    --------
    tuple: (datos_audio, tasa_muestreo, bits)
        - datos_audio: Array normalizado de floats
        - tasa_muestreo: Frecuencia de muestreo en Hz
        - bits: Profundidad de bits detectada (8, 16, 24, o 32)
    """
    
    # Leer archivo WAV usando scipy
    fs, x = wavfile.read(filepath)
    
    # Normalizar según profundidad de bits
    if x.dtype == np.int16:
        # Audio de 16 bits: rango [-32768, 32767]
        x = x.astype(np.float32) / 32768.0
        bits = 16
        
    elif x.dtype == np.int32:
        # Audio de 32 bits: rango [-2147483648, 2147483647]
        x = x.astype(np.float32) / 2147483648.0
        bits = 32
        
    elif x.dtype == np.int8:
        # Audio de 8 bits: rango [-128, 127]
        x = x.astype(np.float32) / 128.0
        bits = 8
        
    else:
        # Asumir ya normalizado o float32
        x = x.astype(np.float32)
        # Inferir profundidad de bits del valor máximo
        if np.max(np.abs(x)) <= 1.0:
            bits = 24  # Probablemente 24-bit normalizado
        else:
            bits = 16
    
    return x, fs, bits


# ============================================================================
# Ejecución principal - Prueba simple
# ============================================================================
if __name__ == "__main__":
    """
    Prueba rápida al ejecutar este archivo directamente.
    """
    print("Detector de Pico Verdadero - Python (ITU-R BS.1770-5)")
    print("=" * 50)
    
    # Generar señal de prueba: seno de 17kHz
    # Alta frecuencia elegida porque está cerca de Nyquist (24kHz a 48kHz)
    # Aquí es donde los picos verdaderos tienen más probabilidad de diferir de los picos de muestra
    fs = 48000
    duracion = 0.1
    t = np.linspace(0, duracion, int(fs * duracion), endpoint=False)
    
    print("\nPrueba: Seno de alta frecuencia (17 kHz)")
    x = np.sin(2 * np.pi * 17000 * t)
    
    # Comparar pico de muestra vs pico verdadero
    pm = sample_peak(x)
    pv, idx, tiempo = true_peak_detector(x, fs, 4)
    
    print(f"  Pico de Muestra: {pm:.6f} ({20*np.log10(pm):.2f} dB)")
    print(f"  Pico Verdadero:  {pv:.6f} ({20*np.log10(pv):.2f} dB)")
    print(f"  Diferencia:      {20*np.log10(pv/pm):.2f} dB")
