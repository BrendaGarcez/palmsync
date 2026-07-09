import serial
import time

SERIAL_PORT = 'COM5'
BAUD_RATE = 9600

print("==========================================================")
print("     TESTE DE COMUNICAÇÃO SERIAL DIRETA COM OS SERVOS     ")
print("==========================================================")

try:
    print(f"Conectando ao Arduino em {SERIAL_PORT} a {BAUD_RATE} bps...")
    arduino = serial.Serial(port=SERIAL_PORT, baudrate=BAUD_RATE, timeout=1)
    time.sleep(2)  # Aguarda o Arduino resetar e se estabilizar
    print("Conectado com sucesso!\n")
    
    # Executa 3 ciclos de testes
    for i in range(3):
        print(f"--- Iniciando Ciclo {i+1} ---")
        
        # 1. Envia 0 graus para todos os 6 servos
        print("Enviando 0 graus para todos... (Dados: '0,0,0,0,0,0\\n')")
        arduino.write(b"0,0,0,0,0,0\n")
        time.sleep(2.5)
        
        # 2. Envia 90 graus para todos os 6 servos
        print("Enviando 90 graus para todos... (Dados: '90,90,90,90,90,90\\n')")
        arduino.write(b"90,90,90,90,90,90\n")
        time.sleep(2.5)
        
        # 3. Envia 180 graus para todos os 6 servos
        print("Enviando 180 graus para todos... (Dados: '180,180,180,180,180,180\\n')")
        arduino.write(b"180,180,180,180,180,180\n")
        time.sleep(2.5)
        
    print("----------------------------------------------------------")
    print("Teste finalizado com sucesso!")
except Exception as e:
    print(f"\n[ERRO NO TESTE]: {e}")
    print("Verifique se o Arduino está conectado e se o código 'control_servos.ino' foi gravado!")
finally:
    if 'arduino' in locals() and arduino.is_open:
        arduino.close()
        print("\nConexão serial encerrada de forma limpa.")
