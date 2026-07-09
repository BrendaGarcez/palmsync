import cv2
import mediapipe as mp
import serial
import time


try:
    ser = serial.Serial('COM3', 9600, timeout=1)
    time.sleep(2)
except:
    ser = None
    print("Arduino não detectado. Rodando em modo simulação.")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

cap = cv2.VideoCapture(0)

def get_angle(ponta, base):
    
    return 180 if ponta < base else 0

while cap.isOpened():
    success, img = cap.read()
    if not success: break

    img = cv2.flip(img, 1)
    results = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lms = handLms.landmark
            
            # Mapeando os 5 dedos (Polegar é o mais chatinho, usamos o X)
            # Dedo: Polegar, Indicador, Médio, Anelar, Mínimo
            polegar = 180 if lms[4].x > lms[3].x else 0
            indicador = get_angle(lms[8].y, lms[6].y)
            medio = get_angle(lms[12].y, lms[10].y)
            anelar = get_angle(lms[16].y, lms[14].y)
            minimo = get_angle(lms[20].y, lms[18].y)

            angulos = [polegar, indicador, medio, anelar, minimo]
            
            # Criando a string: "180,0,180,180,0$"
            msg = ",".join(map(str, angulos)) + "$"
            
            if ser:
                ser.write(msg.encode())
            
            print(f"Enviando: {msg}") 

    cv2.imshow("PalmSync - Python", img)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()