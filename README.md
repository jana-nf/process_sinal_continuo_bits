# Do Sinal Contínuo aos Bits: Laboratório Interativo de Processamento de Sinais no Marimo.

[![Open in molab](https://molab.marimo.io/molab-shield.svg)](https://molab.marimo.io/notebooks/nb_j1r3zJszExtg9d5JtNdQai)

Notebook interativo em Python desenvolvido no **Marimo** para explorar, de forma visual e reativa, a passagem de um sinal contínuo para amostras quantizadas (`array`), palavras binárias (*bits*), análise espectral (FFT), filtragem digital e referência de aquisição em **MicroPython**.

## 🎯 Problema
Conceitos fundamentais de processamento digital de sinais como amostragem, quantização, representação vetorial, binarização em bits, filtragem e análise em frequência costumam parecer abstratos quando estudados apenas de forma estática ou isolada.

## 💡 Solução
Implementação de um *notebook* reativo no Marimo com controles interativos para simular sinais, aplicar conversão analógico-digital (A/D) simplificada, inspecionar o *array* e os *bits* gerados, adicionar ruído, testar filtragem por média móvel, visualizar o espectro via FFT e apresentar um exemplo de referência em MicroPython.

## ⚙️ Funcionalidades
* **Seleção de sinais:** senoide pura, soma de duas senoides e sinal biomédico sintético (estilo ECG).
* **Controles reativos:** ajuste de frequência base, frequência de amostragem ($f_s$), número de bits, duração, nível de ruído e janela do filtro de média móvel.
* **Inspeção de dados:** visualização de amostras quantizadas em `numpy.ndarray`, palavras binárias de $N$ bits e *bitstream*.
* **Visualizações:** gráficos de amostragem/quantização no tempo, comparação antes/depois da filtragem e espectro de amplitude via `np.fft.rfft`.
* **Referência embarcada:** trecho de código em MicroPython ilustrando leitura de pino ADC, armazenamento em `array` e formatação em binário.

## 🛠️ Tecnologias Utilizadas
* **Python**
* **Marimo** (`molab.marimo.io`)
* **NumPy** e **Matplotlib**
* **MicroPython** (código de referência para hardware/ADC)

## 🚀 Próximos Passos
* Expandir exemplos de sinais e testes de filtragem.
* Explorar detecção de picos / intervalo R–R em sinais estilo ECG.
* Aprofundar a integração conceitual e prática com aquisição de sinais em microcontroladores e aplicações em dados/saúde.
