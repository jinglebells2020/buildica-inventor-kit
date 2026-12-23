// Inventor kit. Classic ESP32 and Arduino-ESP32 3.x, no external libraries.
// Read README.md before wiring. HC-SR04 ECHO needs a voltage divider.
// The reported angle is a command estimate. The servo has no position feedback.
#include <Arduino.h>

constexpr uint8_t SERVO_PIN = 25;
constexpr uint8_t TRIG_PIN = 23;
constexpr uint8_t ECHO_PIN = 34;
constexpr int CENTRE_US = 1500;
constexpr int US_PER_DEG = 10;     // Nominal only. Calibrate with a protractor.
constexpr int LIMIT_DEG = 20;
constexpr int STEP_DEG = 2;
constexpr uint32_t TIMEOUT_US = 25000;
constexpr uint32_t REST_MS = 90;    // Time to settle after each small step
constexpr uint32_t PING_MS = 70;    // Minimum time from one launch to the next

static_assert(LIMIT_DEG > 0 && STEP_DEG > 0 && LIMIT_DEG % STEP_DEG == 0,
              "Use a positive limit divisible by the step");
static_assert(CENTRE_US - LIMIT_DEG * US_PER_DEG >= 1300 &&
              CENTRE_US + LIMIT_DEG * US_PER_DEG <= 1700,
              "Keep starter pulse widths between 1300 and 1700 us");

bool attached = false;
bool scanning = false;
int angleCmd = 0;
int stepDir = STEP_DEG;
int attempts = 0;
int countGood = 0;
float readings[3];
uint32_t nextMs = 0;

void disableScanner() {
  scanning = false;
  digitalWrite(TRIG_PIN, LOW);
  if (attached) {
    ledcWrite(SERVO_PIN, 0);
    ledcDetach(SERVO_PIN);
  }
  attached = false;
  pinMode(SERVO_PIN, OUTPUT);
  digitalWrite(SERVO_PIN, LOW);
  Serial.println("# PWM off. Motor power is still connected. Reset to re-centre.");
}

bool pointAt(int degrees) {
  const int pulse = CENTRE_US + degrees * US_PER_DEG;
  const uint32_t ticks = (pulse * 65536UL + 10000UL) / 20000UL;
  if (!attached || !ledcWrite(SERVO_PIN, ticks)) {
    disableScanner();
    Serial.println("# PWM error. Check board selection and GPIO.");
    return false;
  }
  angleCmd = degrees;
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, LOW);
  pinMode(ECHO_PIN, INPUT); // GPIO34 uses the external divider as its pull-down.
  attached = ledcAttach(SERVO_PIN, 50, 16);
  if (!pointAt(0)) return;
  Serial.println("# Holding centre. Send s to scan, x to disable until reset.");
}

float sampleCm() {
  if (digitalRead(ECHO_PIN) == HIGH) return -1.0f;
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(3);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(12);
  digitalWrite(TRIG_PIN, LOW);
  const uint32_t width = pulseIn(ECHO_PIN, HIGH, TIMEOUT_US);
  const float cm = width * 0.01715f; // Approx. 343 m/s, out and back
  return (cm >= 2.0f && cm <= 400.0f) ? cm : -1.0f;
}

void reportRange() {
  Serial.printf("%d,", angleCmd);
  if (countGood == 3) {
    float a = readings[0], b = readings[1], c = readings[2];
    const float middle = a + b + c - min(a, min(b,c)) - max(a, max(b,c));
    Serial.printf("%.1f", middle);
  } else {
    Serial.print("NA");
  }
  Serial.printf(",%d\n", countGood);
}

void loop() {
  while (Serial.available()) {
    const int key = Serial.read();
    if (key == 'x' || key == 'X') {
      disableScanner();
      return;
    }
    if ((key == 's' || key == 'S') && attached && !scanning) {
      scanning = true;
      Serial.println("command_deg,median_cm,valid_of_3");
      nextMs = millis() + 800;
    }
  }
  if (!scanning || int32_t(millis() - nextMs) < 0) {
    delay(1);
    return;
  }

  const uint32_t startMs = millis();
  const float sample = sampleCm();
  if (sample >= 0) readings[countGood++] = sample;
  ++attempts;
  if (attempts < 3) {
    nextMs = startMs + PING_MS;
    return;
  }

  reportRange();
  attempts = 0;
  countGood = 0;
  if (angleCmd >= LIMIT_DEG || angleCmd <= -LIMIT_DEG) stepDir = -stepDir;
  if (pointAt(angleCmd + stepDir)) nextMs = millis() + REST_MS;
}
