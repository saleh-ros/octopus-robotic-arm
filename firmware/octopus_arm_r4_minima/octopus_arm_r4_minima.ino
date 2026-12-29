#include <Servo.h>

// Pin order matches ROS 2: [servo_0_xp, servo_1_yp, servo_2_xm, servo_3_ym]
const uint8_t SERVO_PINS[4] = {9, 6, 5, 3};
const int MIN_US = 544;
const int MAX_US = 2400;

Servo servos[4];
char rxBuf[48];
uint8_t rxIdx = 0;

void writeAll(int a0, int a1, int a2, int a3) {
  int vals[4] = {a0, a1, a2, a3};
  for (uint8_t i = 0; i < 4; i++) {
    servos[i].write(constrain(vals[i], 0, 180));
  }
}

void processLine(const char* line) {
  if (line[0] == 'S' || line[0] == 's') {
    int a0, a1, a2, a3;
    if (sscanf(line + 1, ",%d,%d,%d,%d", &a0, &a1, &a2, &a3) == 4) {
      writeAll(a0, a1, a2, a3);
    }
  } else if (line[0] == 'C' || line[0] == 'c') {
    writeAll(90, 90, 90, 90);
    Serial.println("CENTERED");
  } else if (line[0] == 'P' || line[0] == 'p') {
    Serial.println("OK:R4_MINIMA_9653");
  }
}

void setup() {
  for (uint8_t i = 0; i < 4; i++) {
    servos[i].attach(SERVO_PINS[i], MIN_US, MAX_US);
    servos[i].write(90);
  }
  Serial.begin(115200);
}

void loop() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (rxIdx > 0) {
        rxBuf[rxIdx] = '\0';
        processLine(rxBuf);
        rxIdx = 0;
      }
    } else if (rxIdx < sizeof(rxBuf) - 1) {
      rxBuf[rxIdx++] = c;
    } else {
      rxIdx = 0;
    }
  }
}
