import cv2
import mediapipe as mp
import sys
import traceback
import math
import time
import serial

# ==============================================================================
# CONFIGURAÇÕES DE COMUNICAÇÃO SERIAL
# ==============================================================================
# IMPORTANTE: Altere para a porta correta onde seu Arduino está conectado (ex: 'COM3', 'COM4' no Windows, ou '/dev/ttyUSB0' no Linux)
SERIAL_PORT = 'COM5'  
BAUD_RATE = 9600

# Inicializa a conexão Serial com o Arduino
try:
    arduino = serial.Serial(port=SERIAL_PORT, baudrate=BAUD_RATE, timeout=0.1)
    time.sleep(2)  # Aguarda a inicialização e reset do Arduino após conectar
    print(f"Conectado com sucesso ao Arduino na porta: {SERIAL_PORT}!")
except Exception as e:
    print(f"\n[AVISO] Não foi possível abrir a porta {SERIAL_PORT}.")
    print("O código rodará em MODO SIMULAÇÃO (exibindo os ângulos na tela).")
    print("Para controlar o Arduino físico, verifique a porta no Gerenciador de Dispositivos e ajuste 'SERIAL_PORT' no código.\n")
    arduino = None

# ==============================================================================
# CONFIGURAÇÕES DO MEDIAPIPE E OPENCV
# ==============================================================================
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

try:
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,  # Aumentado para 0.7 para maior estabilidade
        min_tracking_confidence=0.7
    )
    print("Modelo MediaPipe Hand Tracking carregado com sucesso!")
except FileNotFoundError:
    print("O MediaPipe não conseguiu abrir os arquivos internos do modelo.")
    print("Verifique se Python, projeto e .venv estão em caminho sem acento.")
    sys.exit(1)
except Exception:
    traceback.print_exc()
    sys.exit(1)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Não foi possível abrir a câmera.")
    hands.close()
    sys.exit(1)

# ==============================================================================
# FUNÇÕES MATEMÁTICAS AUXILIARES
# ==============================================================================
def get_distance(p1, p2):
    """Calcula a distância euclidiana 3D entre dois landmarks da mão."""
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)

def map_val(val, in_min, in_max, out_min, out_max):
    """Mapeia um valor proporcionalmente de um intervalo de origem para um de destino."""
    val = max(in_min, min(val, in_max))  # Limita o valor de entrada nos extremos
    return int(out_min + (val - in_min) * (out_max - out_min) / (in_max - in_min))

print("\n--- Sistema de Controle Iniciado ---")
print("-> Posicione sua mão na frente da webcam.")
print("-> Pressione a tecla 'q' na janela de vídeo para sair.\n")

last_send_time = time.time()
send_interval = 0.05  # Envia dados a cada 50ms (20 vezes por segundo) para evitar atraso/latência na serial

while True:
    success, img = cap.read()
    if not success:
        print("Não foi possível capturar imagem da webcam.")
        break

    # Espelha a imagem para ficar natural (efeito espelho)
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    # Valores neutros padrão (90 graus para todos os servos)
    angles = [90, 90, 90, 90, 90, 90]

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            # Desenha as conexões e articulações da mão detectada
            mp_drawing.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
            
            landmarks = handLms.landmark
            
            # 1. Distância de Referência (tamanho da palma: da base do punho [0] à base do dedo médio [9])
            # Isso impede que o sistema fique instável se você afastar ou aproximar a mão da câmera.
            ref_dist = get_distance(landmarks[0], landmarks[9])
            if ref_dist == 0:
                ref_dist = 0.001
                
            # 2. Calcular distâncias normalizadas de cada dedo
            # Polegar: distância da ponta (4) à base do dedo indicador (5)
            d_thumb = get_distance(landmarks[4], landmarks[5]) / ref_dist
            # Indicador: distância da ponta (8) à base do punho (0)
            d_index = get_distance(landmarks[8], landmarks[0]) / ref_dist
            # Médio: distância da ponta (12) à base do punho (0)
            d_middle = get_distance(landmarks[12], landmarks[0]) / ref_dist
            # Anelar: distância da ponta (16) à base do punho (0)
            d_ring = get_distance(landmarks[16], landmarks[0]) / ref_dist
            # Mínimo: distância da ponta (20) à base do punho (0)
            d_pinky = get_distance(landmarks[20], landmarks[0]) / ref_dist
            
            # 3. Calcular a inclinação da mão para controlar a Rotação do Punho (servo 6)
            # Vetor da base do punho [0] ao início do dedo médio [9]
            vx = landmarks[9].x - landmarks[0].x
            vy = landmarks[9].y - landmarks[0].y # No OpenCV, Y cresce para baixo, então invertemos na conta
            wrist_angle_deg = math.degrees(math.atan2(-vy, vx))
            
            # 4. Mapear as distâncias proporcionais para ângulos de servo (0 a 180 graus)
            # Calibrados empiricamente para uma mão humana padrão:
            angles[0] = map_val(d_thumb, 0.4, 1.0, 0, 180)       # Polegar
            angles[1] = map_val(d_index, 1.1, 2.1, 0, 180)       # Indicador
            angles[2] = map_val(d_middle, 1.1, 2.2, 0, 180)      # Médio
            angles[3] = map_val(d_ring, 1.1, 2.1, 0, 180)        # Anelar
            angles[4] = map_val(d_pinky, 1.0, 1.9, 0, 180)       # Mínimo
            angles[5] = map_val(wrist_angle_deg, 45, 135, 0, 180) # Rotação do Punho (inclinação lateral)

            # Exibe os ângulos em tempo real no topo da janela do vídeo
            cv2.putText(img, f"Angulos: {angles}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # 5. Transmissão controlada de dados via Porta Serial para o Arduino
    current_time = time.time()
    if arduino and (current_time - last_send_time >= send_interval):
        # Transforma a lista de 6 ângulos em string separada por vírgulas terminada com \n (ex: "90,120,45,180,90,90\n")
        data_str = ",".join(map(str, angles)) + "\n"
        try:
            arduino.write(data_str.encode('utf-8'))
            last_send_time = current_time
        except Exception as e:
            print(f"[ERRO] Falha ao enviar dados pela serial: {e}")
            arduino = None  # Se falhar, passa a rodar em modo simulação para evitar travamentos

    # Mostra a imagem processada com as marcações da mão
    cv2.imshow("Teste Final", img)

    # Pressione 'q' para sair
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Finalização dos recursos
cap.release()
if arduino:
    arduino.close()
hands.close()
cv2.destroyAllWindows()
print("Sistema encerrado com sucesso.")