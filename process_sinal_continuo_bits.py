# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "altair==6.3.0",
#     "duckdb==2.0.1",
#     "marimo-lens>=0.2.3",
#     "mcp>=2.0.0",
#     "nbformat==5.11.1",
#     "openai==3.63.0",
#     "polars[pyarrow]==2.2.0",
#     "pyserial==3.5",
#     "pytest==9.2.0",
#     "python-lsp-ruff==2.3.4",
#     "python-lsp-server==1.15.0",
#     "sqlglot==30.37.0",
#     "vegafusion==2.0.3",
#     "vl-convert-python==1.9.0.post1",
#     "websockets==17.4",
# ]
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo 

    return (mo,)


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np

    return np, plt


@app.cell
def _(mo):
    tipo_sinal = mo.ui.dropdown(
        options=["Senoide pura", "Soma de duas senoides", "ECG sintético"],
        value="ECG sintético",
        label="Tipo de sinal",
    )
    freq_sinal = mo.ui.slider(
        start=1.0, stop=20.0, step=0.5, value=1.5, label="Frequência base / FC (Hz)"
    )
    fs = mo.ui.slider(
        start=50, stop=250, step=10, value=150, label="Frequência de amostragem fs (Hz)"
    )
    n_bits = mo.ui.slider(
        start=2, stop=8, step=1, value=4, label="Resolução (número de bits)"
    )
    duracao = mo.ui.slider(
        start=0.5, stop=3.0, step=0.5, value=2.0, label="Duração (s)"
    )
    nivel_ruido = mo.ui.slider(
        start=0.0, stop=0.5, step=0.05, value=0.15, label="Nível de ruído"
    )
    janela_filtro = mo.ui.slider(
        start=1,
        stop=11,
        step=2,
        value=3,
        label="Janela do filtro de média móvel (amostras)",
    )

    mo.hstack(
        [tipo_sinal, freq_sinal, fs, n_bits, duracao, nivel_ruido, janela_filtro],
        justify="start",
        wrap=True,
    )
    return (
        duracao,
        freq_sinal,
        fs,
        janela_filtro,
        n_bits,
        nivel_ruido,
        tipo_sinal,
    )


@app.cell
def _(np):
    def gerar_sinal(t, tipo, freq):
        if tipo == "Senoide pura":
            return np.sin(2 * np.pi * freq * t)
        if tipo == "Soma de duas senoides":
            return 0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(
                2 * np.pi * (freq * 3) * t
            )

        # ECG sintético simplificado: ondas P, Q, R, S e T repetidas por batimento
        periodo = 1.0 / freq
        fase = np.mod(t, periodo) / periodo

        onda_p = 0.15 * np.exp(-((fase - 0.18) / 0.04) ** 2)
        onda_q = -0.20 * np.exp(-((fase - 0.28) / 0.015) ** 2)
        pico_r = 1.00 * np.exp(-((fase - 0.30) / 0.012) ** 2)
        onda_s = -0.25 * np.exp(-((fase - 0.32) / 0.015) ** 2)
        onda_t = 0.30 * np.exp(-((fase - 0.55) / 0.06) ** 2)

        sinal_ecg = onda_p + onda_q + pico_r + onda_s + onda_t
        return (sinal_ecg / np.max(np.abs(sinal_ecg))) * 0.95

    return (gerar_sinal,)


@app.cell
def _(duracao, freq_sinal, gerar_sinal, np, tipo_sinal):
    # Eixo de tempo denso para simular o sinal contínuo ("analógico")
    t_continuo = np.linspace(0, duracao.value, 2000, endpoint=False)
    sinal_continuo = gerar_sinal(t_continuo, tipo_sinal.value, freq_sinal.value)
    return sinal_continuo, t_continuo


@app.cell
def _(
    duracao,
    freq_sinal,
    fs,
    gerar_sinal,
    n_bits,
    nivel_ruido,
    np,
    tipo_sinal,
):
    rng = np.random.default_rng(42)

    # 1. Amostragem (discretização no tempo) + ruído opcional
    n_amostras = int(duracao.value * fs.value)
    t_amostrado = np.arange(n_amostras) / fs.value
    sinal_limpo = gerar_sinal(t_amostrado, tipo_sinal.value, freq_sinal.value)
    ruido = rng.normal(0.0, nivel_ruido.value, size=n_amostras)
    sinal_amostrado = sinal_limpo + ruido

    # 2. Quantização uniforme sem sinal em [0, 2^N - 1]
    n_niveis = 2 ** n_bits.value
    sinal_norm = (np.clip(sinal_amostrado, -1.0, 1.0) + 1.0) / 2.0
    array_quantizado = np.clip(
        np.round(sinal_norm * (n_niveis - 1)), 0, n_niveis - 1
    ).astype(int)

    # Reconversão aproximada para amplitude em [-1, 1] apenas para visualização
    sinal_quantizado_reconstruido = (array_quantizado / (n_niveis - 1)) * 2.0 - 1.0

    # 3. Binarização (cada amostra inteira vira palavra de N bits)
    palavras_bits = [
        format(int(val), f"0{n_bits.value}b") for val in array_quantizado
    ]
    bitstream = "".join(palavras_bits)
    return (
        array_quantizado,
        bitstream,
        n_amostras,
        n_niveis,
        palavras_bits,
        sinal_amostrado,
        sinal_limpo,
        sinal_quantizado_reconstruido,
        t_amostrado,
    )


@app.cell
def _(
    array_quantizado,
    bitstream,
    mo,
    n_amostras,
    n_bits,
    n_niveis,
    palavras_bits,
):
    amostras_preview = list(enumerate(zip(array_quantizado[:12], palavras_bits[:12])))
    linhas_tabela = "\n".join(
        [f"| {idx} | {q} | `{bits}` |" for idx, (q, bits) in amostras_preview]
    )

    mo.md(
        f"""
        ### Do sinal ao array e aos bits
        * **Total de amostras:** `{n_amostras}` | **Níveis de quantização:** `{n_niveis}` (`0` a `{n_niveis - 1}` em `{n_bits.value}` bits)
        * **Array quantizado (primeiras 12 amostras):** `{array_quantizado[:12]}`
        * **Bitstream contínuo (primeiros {min(len(bitstream), 48)} bits):** `{bitstream[:48]}`

        | Índice | Valor Quantizado | Palavra Binária ({n_bits.value} bits) |
        | :---: | :---: | :---: |
        {linhas_tabela}
        """
    )
    return


@app.cell
def _(
    plt,
    sinal_amostrado,
    sinal_continuo,
    sinal_quantizado_reconstruido,
    t_amostrado,
    t_continuo,
):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(t_continuo, sinal_continuo, label="Sinal contínuo (referência)", alpha=0.7)
    ax.step(
        t_amostrado,
        sinal_quantizado_reconstruido,
        where="post",
        label="Sinal quantizado (degraus)",
        linewidth=1.5,
    )
    ax.scatter(
        t_amostrado,
        sinal_amostrado,
        color="black",
        s=18,
        zorder=5,
        label="Amostras",
    )
    ax.set_xlabel("Tempo (s)")
    ax.set_ylabel("Amplitude")
    ax.set_title("Amostragem e quantização no domínio do tempo")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")
    plt.tight_layout()

    fig
    return


@app.cell
def _(fs, np, plt, sinal_amostrado):
    # Transformada Rápida de Fourier (metade positiva do espectro em Hz)
    n_fft = len(sinal_amostrado)
    frequencias = np.fft.rfftfreq(n_fft, d=1.0 / fs.value)
    magnitude = np.abs(np.fft.rfft(sinal_amostrado)) / max(n_fft / 2, 1)

    fig_fft, ax_fft = plt.subplots(figsize=(9, 3.5))
    ax_fft.plot(frequencias, magnitude)
    ax_fft.set_xlabel("Frequência (Hz)")
    ax_fft.set_ylabel("Amplitude")
    ax_fft.set_title("Análise espectral (FFT)")
    ax_fft.grid(True, alpha=0.3)
    plt.tight_layout()

    fig_fft
    return


@app.cell
def _(janela_filtro, np, plt, sinal_amostrado, sinal_limpo, t_amostrado):
    k = janela_filtro.value
    kernel = np.ones(k) / k
    sinal_filtrado = np.convolve(sinal_amostrado, kernel, mode="same")

    fig_comp, ax_comp = plt.subplots(figsize=(9, 3.8))
    ax_comp.plot(
        t_amostrado,
        sinal_amostrado,
        label="Sinal amostrado (com ruído)",
        alpha=0.55,
    )
    ax_comp.plot(
        t_amostrado,
        sinal_filtrado,
        label=f"Filtrado (média móvel k={k})",
        linewidth=2.0,
    )
    ax_comp.plot(
        t_amostrado,
        sinal_limpo,
        label="Sinal original (sem ruído)",
        linestyle="--",
        alpha=0.8,
    )
    ax_comp.set_xlabel("Tempo (s)")
    ax_comp.set_ylabel("Amplitude")
    ax_comp.set_title("Redução de ruído com filtro digital de média móvel")
    ax_comp.grid(True, alpha=0.3)
    ax_comp.legend(loc="upper right")
    plt.tight_layout()

    fig_comp
    return


@app.cell
def _(np, sinal_amostrado):
    import array

    # Simulação executável com sinal amostrado e converter para escala ADC de 12 bits (0 a 4095)
    _rng = np.random.default_rng(123)
    amostras_hw = array.array("H")  # "H" = inteiro sem sinal de 16 bits
    total_leituras = min(20, len(sinal_amostrado))

    for _val in sinal_amostrado[:total_leituras]:
        _norm = (np.clip(_val, -1.0, 1.0) + 1.0) / 2.0
        _adc_sim = int(np.clip(np.round(_norm * 4095) + _rng.integers(-10, 11), 0, 4095))
        amostras_hw.append(_adc_sim)

    bits_12 = [format(val, "012b") for val in amostras_hw[:5]]
    amostras_5 = list(amostras_hw[:5])
    return


@app.cell
def _(mo, np, time):
    import serial
    import serial.tools.list_ports
    import subprocess
    import json

    # Tenta descobrir a porta serial do ESP32
    _portas = [str(p) for p in serial.tools.list_ports.comports()]
    _porta_esp32 = None

    for _p in _portas:
        # Heurística: ESP32 geralmente aparece como /dev/ttyUSB* ou COM*
        if "ttyUSB" in _p or "ttyACM" in _p or "COM" in _p:
            _porta_esp32 = _p.split(" ")[0]
            break

    _erro_conexao = None
    _amostras_hw_real = None
    _bits_12_hw_real = None
    _método = None

    # ------------------------------------------------------------------
    # Abordagem 1: mpremote 
    # Instalação: pip install mpremote
    # ------------------------------------------------------------------
    _codigo_mpremote = """
    from machine import ADC, Pin
    import array, time
    adc = ADC(Pin(34))
    adc.atten(ADC.ATTN_11DB)
    amostras_hw = array.array("H")
    for _ in range(20):
        amostras_hw.append(adc.read())
        time.sleep_ms(10)
    print(list(amostras_hw[:5]))
    """

    if _porta_esp32 is not None:
        try:
            _resultado = subprocess.run(
                ["mpremote", "connect", _porta_esp32, "exec", _codigo_mpremote],
                capture_output=True, text=True, timeout=15
            )
            _saída = _resultado.stdout.strip()
            # Tenta interpretar a lista impressa pelo ESP32
            if _saída.startswith("[") and _saída.endswith("]"):
                _amostras_hw_real = eval(_saída)
                _bits_12_hw_real = [format(v, "012b") for v in _amostras_hw_real[:5]]
                _método = "mpremote"
            else:
                _erro_conexao = _resultado.stderr.strip() or _saída
        except Exception as _e:
            _erro_conexao = f"mpremote: {_e}"

        # ------------------------------------------------------------------
        # Abordagem 2: pyserial (baixo nível — envia comandos direto ao REPL)
        # Instalação: pip install pyserial
        # ------------------------------------------------------------------
        if _amostras_hw_real is None and _erro_conexao:
            try:
                with serial.Serial(_porta_esp32, 115200, timeout=2) as _ser:
                    _ser.write(b"\x03")          # Ctrl-C: interrompe programa em execução
                    _ser.write(b"\r\x04")       # Ctrl-D: soft reboot (entra REPL limpo)
                    time.sleep(1)
                    _ser.reset_input_buffer()
                    # Envia o código linha por linha
                    _ser.write(_codigo_mpremote.encode() + b"\r")
                    time.sleep(3)
                    _dados = _ser.read_all().decode(errors="replace")
                    # Procura a linha com a lista de valores
                    for _linha in _dados.splitlines():
                        _linha = _linha.strip()
                        if _linha.startswith("[") and _linha.endswith("]"):
                            _amostras_hw_real = eval(_linha)
                            _bits_12_hw_real = [
                                format(v, "012b") for v in _amostras_hw_real[:5]
                            ]
                            _método = "pyserial"
                            break
                    if _amostras_hw_real is None:
                        _erro_conexao = _erro_conexao + " | pyserial: lista não encontrada na saída"
            except Exception as _e2:
                _erro_conexao = f"{_erro_conexao} | pyserial: {_e2}"

    # ------------------------------------------------------------------
    # Fallback: simulação (mantém o notebook funcional sem hardware)
    # ------------------------------------------------------------------
    if _amostras_hw_real is None:
        _rng_hw = np.random.default_rng(999)
        _amostras_hw_real = list(
            np.clip(np.round(2048 + _rng_hw.normal(0, 800, size=5)), 0, 4095).astype(int)
        ) if hasattr(np, "round") else [2048, 2100, 1980, 2200, 1850]
        _bits_12_hw_real = [format(int(v), "012b") for v in _amostras_hw_real[:5]]
        _método = "simulação (sem hardware conectado)"

    mo.md(
        f"""
        ### Bibliotecas para conectar Marimo ↔ ESP32 (MicroPython)

        | Biblioteca | Instalação | Nível | Função |
        | :--- | :--- | :--- | :--- |
        | **`mpremote`** | `pip install mpremote` | Alto nível | Ferramenta oficial; envia código Python ao ESP32 por USB e devolve a saída |
        | **`pyserial`** | `pip install pyserial` | Baixo nível | Comunicação serial direta com o REPL do ESP32 (UART/USB) |

        > ⚠️ O módulo `machine` **não pode** ser instalado no Python do PC —
        > ele existe apenas no firmware MicroPython gravado no ESP32.
        > O que fazemos é **enviar** código que usa `machine` para o ESP32
        > e **ler** os resultados de volta via serial.

        ---

        **Portas seriais detectadas:** `{_portas if _portas else "nenhuma"}`

        **Porta selecionada:** `{_porta_esp32 if _porta_esp32 else "— (não encontrada)"}`

        **Método usado:** `{_método}`

        **Amostras ADC reais (5 leituras, 0–4095):** `{list(_amostras_hw_real[:5])}`

        **Palavras binárias de 12 bits:** `{_bits_12_hw_real}`

        {f"⚠️ **Erro de conexão:** `{_erro_conexao}`" if _erro_conexao and _método == "simulação (sem hardware conectado)" else ""}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Síntese do Projeto: Do Sinal Contínuo aos Bits e à Análise

    * **O Problema:** os conceitos de sinal analógico, amostragem, quantização, representação em vetor/array, binarização em bits, análise espectral e filtragem costumam parecer desconectados quando estudados apenas de forma teórica ou isolada.
    * **A Solução:** construção de um *notebook* interativo em Python no Marimo que simula um sinal, executa a conversão A/D (amostragem e quantização em *array*), converte cada valor em palavra binária (*bits*), permite adicionar ruído, aplica filtragem digital (média móvel) e inspeciona o espectro de frequências via FFT, acompanhado de uma referência em MicroPython para aquisição em hardware.
    * **O Resultado:** visualização imediata de como a taxa de amostragem, o número de bits, o nível de ruído e o tamanho da janela do filtro afetam a fidelidade do sinal, o tamanho do *bitstream* e as componentes em frequência.
    * **A Entrega:** *notebook* Marimo reproduzível e interativo, estruturado em células modulares com controles reativos, tabelas de amostras/bits, gráficos comparativos e código de referência embarcado.
    * **A "Influência" para o Futuro:** estabelece uma base prática para avançar em sinais biomédicos (como ECG e variabilidade da frequência cardíaca), áudio, compressão de dados e prototipagem em sistemas embarcados/IoT (como ESP32 com MicroPython).
    """)
    return


if __name__ == "__main__":
    app.run()