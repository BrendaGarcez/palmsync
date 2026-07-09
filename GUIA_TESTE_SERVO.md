# 🖐️ Guia de Teste Passo a Passo: Controle de 1 Servo Motor via Visão Computacional

Este guia contém o plano detalhado para você conectar o seu hardware, configurar o software e executar o teste de controle de um servo motor em tempo real utilizando a sua webcam com MediaPipe e Arduino.

---

## 🛠️ 1. Requisitos de Hardware
* 1x Placa **Arduino** (Uno, Nano, Mega, etc.) e cabo USB.
* 1x **Micro Servo Motor** (ex: SG90 de 9g).
* Cabos Jumpers macho-macho ou macho-fêmea para conexões.
* 1x **Webcam** (pode ser a integrada do notebook).

---

## 🔌 2. Esquema de Ligação Física (Conexão do Servo)
Com o Arduino **desconectado** do computador, faça a seguinte ligação:

| Fio do Servo Motor | Função | Conexão no Arduino |
| :--- | :--- | :--- |
| **Marrom ou Preto** | Terra (GND) | Qualquer pino **GND** |
| **Vermelho** | Alimentação (5V) | Pino **5V** |
| **Laranja ou Amarelo** | Sinal (PWM) | **Pino 5** (Dedo Indicador ☝️) |

> ⚠️ **Atenção:** Como estamos usando apenas **1 servo motor**, a alimentação direta pelo pino 5V do Arduino via USB é perfeitamente segura. Caso futuramente você vá usar 3 ou mais servos, ligue o pino VCC (vermelho) dos servos em uma fonte externa de 5V para evitar sobrecarga no Arduino.

---

## 💻 3. Passo 1: Enviando o Código para o Arduino
1. Conecte o seu Arduino na porta USB do computador.
2. Abra a **Arduino IDE**.
3. Abra o arquivo **`control_servos.ino`** localizado na pasta do projeto.
4. Vá em **Ferramentas > Placa** e selecione o modelo do seu Arduino (ex: *Arduino Uno*).
5. Vá em **Ferramentas > Porta** e selecione a porta de comunicação ativa (ex: **`COM3`**, **`COM4`**, etc.).
   * **Anote o número dessa porta COM** (você precisará dele no Python!).
6. Clique no botão **Carregar (Upload)** ➡️ (ícone de seta para a direita).
7. Aguarde a mensagem *"Carregado com sucesso"* na barra inferior da IDE.
8. **Feche o Monitor Serial** da Arduino IDE se ele estiver aberto (a porta COM precisa estar livre para o Python se conectar).

---

## 🐍 4. Passo 2: Configurando o Python e Ambiente Virtual
No Windows, como você já tem uma pasta `.venv` criada no projeto, siga estes passos para abrir o terminal e preparar a execução:

1. Abra o seu terminal de comando (PowerShell ou CMD) na pasta do projeto `PalmSync`.
2. **Ative o ambiente virtual (`.venv`):**
   * No PowerShell:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * No CMD/Prompt de Comando clássico:
     ```cmd
     .venv\Scripts\activate.bat
     ```
3. Abra o arquivo **`maorobotica.py`** no seu editor de código.
4. Vá na **linha 13** e verifique a variável `SERIAL_PORT`:
   ```python
   SERIAL_PORT = 'COM3'  # Altere para a porta que você anotou no passo anterior!
   ```
   * Se o seu Arduino foi reconhecido como `COM4`, mude para `'COM4'`.
5. Salve o arquivo.

---

## 🚀 5. Passo 3: Executando e Testando!
1. Com o ambiente virtual ativado no terminal, execute o script:
   ```powershell
   python maorobotica.py
   ```
2. Você deverá ver as seguintes mensagens no terminal:
   ```text
   Conectado com sucesso ao Arduino na porta: COM3!
   Modelo MediaPipe Hand Tracking carregado com sucesso!
   
   --- Sistema de Controle Iniciado ---
   -> Posicione sua mão na frente da webcam.
   -> Pressione a tecla 'q' na janela de vídeo para sair.
   ```
3. Uma janela chamada **"Teste Final"** abrirá mostrando a imagem da sua webcam.
4. **O Teste:**
   * Posicione a sua mão aberta de forma que a câmera a identifique (linhas verdes e pontos vermelhos devem aparecer desenhados sobre a sua mão).
   * **Dobre e estique o dedo indicador (☝️).**
   * O servo motor conectado ao **Pino 5** deve começar a se mover imitando com extrema precisão o movimento de abrir e fechar do seu dedo indicador!
5. Para encerrar o teste, basta clicar na janela de vídeo e pressionar a tecla **`q`** no seu teclado.

---

## ⚙️ 6. Calibração e Ajustes de Sensibilidade
Se você notar que o servo não está abrindo ou fechando completamente devido ao formato da sua mão ou da câmera, você pode ajustar as distâncias de leitura no próprio arquivo `maorobotica.py`.

Abra o arquivo e localize a **linha 123**:
```python
angles[1] = map_val(d_index, 1.1, 2.1, 0, 180)       # Dedo Indicador
```

* **`1.1` (Dedo Fechado):** Se quando você fechar a mão o servo não girar tudo até o `0`, experimente **aumentar** esse valor levemente (ex: `1.2` ou `1.3`).
* **`2.1` (Dedo Esticado):** Se quando você esticar a mão o servo não chegar a `180`, experimente **diminuir** esse valor levemente (ex: `1.9` ou `2.0`).

---

## 🔍 7. Solução de Problemas Comuns
* **Erro `Access is denied` ou `Port is busy` no Python:**
  * *Motivo:* Outro programa está usando a porta COM. Geralmente é o Monitor Serial da Arduino IDE que ficou aberto.
  * *Solução:* Feche o Monitor Serial ou a própria Arduino IDE e tente rodar o Python novamente.
* **O Servo se move desordenadamente ou vibra muito:**
  * *Motivo:* Ruído ou luz fraca fazendo o MediaPipe perder a mão de vista constantemente.
  * *Solução:* Vá para um local mais iluminado. Você também pode aumentar a confiança mínima de detecção na **linha 37** do Python (`min_detection_confidence=0.8`).
* **Mensagem `AVISO: Não foi possível abrir a porta`:**
  * *Motivo:* O número da porta COM configurada na linha 13 está incorreto ou o cabo USB está desconectado.
  * *Solução:* Verifique no Gerenciador de Dispositivos do Windows qual é o número da porta correta do seu Arduino.
