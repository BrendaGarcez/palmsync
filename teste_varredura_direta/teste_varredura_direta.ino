#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// Inicializa a controladora PCA9685
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define SERVOMIN 150  // Pulso mínimo (0 graus)
#define SERVOMAX 600  // Pulso máximo (180 graus)
#define SERVO_FREQ 50 // Frequência padrão de servos analógicos (50Hz)

// Converte ângulo (0-180) para o pulso correspondente no PCA9685
uint16_t angleToPulse(int angle) {
  angle = constrain(angle, 0, 180);
  return map(angle, 0, 180, SERVOMIN, SERVOMAX);
}

void setup() {
  Serial.begin(9600);
  Serial.println("=== TESTE DE VARREDURA FÍSICA DOS SERVOS (PCA9685) ===");
  
  pwm.begin();
  pwm.setOscillatorFrequency(27000000);
  pwm.setPWMFreq(SERVO_FREQ);
  
  delay(500);
}

void loop() {
  // 1. Move todos os canais para 0 graus
  Serial.println("-> Movendo todos os canais para 0 graus...");
  for (int ch = 0; ch < 6; ch++) {
    pwm.setPWM(ch, 0, angleToPulse(0));
  }
  delay(2000); // Aguarda 2 segundos nessa posição

  // 2. Move todos os canais para 90 graus (Posição Neutra)
  Serial.println("-> Movendo todos os canais para 90 graus (Neutro)...");
  for (int ch = 0; ch < 6; ch++) {
    pwm.setPWM(ch, 0, angleToPulse(90));
  }
  delay(2000);

  // 3. Move todos os canais para 180 graus
  Serial.println("-> Movendo todos os canais para 180 graus...");
  for (int ch = 0; ch < 6; ch++) {
    pwm.setPWM(ch, 0, angleToPulse(180));
  }
  delay(2000);
}
