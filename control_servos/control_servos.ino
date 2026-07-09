#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// PCA9685 no endereco I2C padrao 0x40
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define NUM_SERVOS 6

// MG995 / SG90: ajuste SERVOMIN e SERVOMAX se necessario
#define SERVOMIN 150
#define SERVOMAX 600
#define SERVO_FREQ 50

// Canais 0-5 no PCA9685 (polegar, indicador, medio, anelar, minimo, punho)
const uint8_t SERVO_CHANNELS[NUM_SERVOS] = {0, 1, 2, 3, 4, 5};

int servoAngles[NUM_SERVOS] = {90, 90, 90, 90, 90, 90};

// Converte angulo (0-180) para largura de pulso do PCA9685
uint16_t angleToPulse(int angle)
{
  angle = constrain(angle, 0, 180);
  return map(angle, 0, 180, SERVOMIN, SERVOMAX);
}

void setServoAngle(uint8_t channel, int angle)
{
  pwm.setPWM(channel, 0, angleToPulse(angle));
}

void applyAllServos()
{
  for (uint8_t i = 0; i < NUM_SERVOS; i++)
  {
    setServoAngle(SERVO_CHANNELS[i], servoAngles[i]);
  }
}

// Espera linha no formato: "90,120,45,180,90,90"
void parseSerialLine(String line)
{
  line.trim();
  if (line.length() == 0)
    return;

  int idx = 0;
  int start = 0;

  while (idx < NUM_SERVOS)
  {
    int comma = line.indexOf(',', start);
    String token;

    if (comma == -1)
    {
      token = line.substring(start);
      idx = NUM_SERVOS - 1;
    }
    else
    {
      token = line.substring(start, comma);
      start = comma + 1;
    }

    servoAngles[idx] = constrain(token.toInt(), 0, 180);
    idx++;

    if (comma == -1)
      break;
  }

  applyAllServos();
}

void setup()
{
  Serial.begin(9600);
  Serial.println("PCA9685 pronto. Aguardando 6 angulos pela serial...");

  pwm.begin();
  pwm.setOscillatorFrequency(27000000);
  pwm.setPWMFreq(SERVO_FREQ);

  delay(10);
  applyAllServos();
}

void loop()
{
  if (Serial.available() > 0)
  {
    String line = Serial.readStringUntil('\n');
    parseSerialLine(line);
  }
}
