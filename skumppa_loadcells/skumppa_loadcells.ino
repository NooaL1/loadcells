#include <HX711.h>

// HX711 pinnit: {DT, SCK} per cell
const uint8_t PINS[4][2] = {
  {2, 3},   // cell 1
  {4, 5},   // cell 2
  {6, 7},   // cell 3
  {8, 9}    // cell 4
};

// Kalibraatiokertoimet - kalibroitu 211g referenssipainolla.
// Cell 3 ja 4 negatiivisia koska A+/A- johdot ovat kytketty toisin pain - etumerkki kaantyy.
float CALIBRATION[4] = {999.05, 904.98, -1021.14, -1802.39};

// Kynnys jolla cell katsotaan "lasi paalla" (grammoina)
const float PRESENCE_THRESHOLD = 5.0;

// Lukunopeus
const unsigned long SAMPLE_INTERVAL_MS = 100;  // 10 Hz

// Tulostustila
bool verboseMode = true;   // true = human-readable, false = CSV

HX711 cells[4];
unsigned long lastSample = 0;

void setup() {
  Serial.begin(115200);
  while (!Serial) {}

  for (int i = 0; i < 4; i++) {
    cells[i].begin(PINS[i][0], PINS[i][1]);
    cells[i].set_scale(CALIBRATION[i]);
    cells[i].tare(10);
  }

  Serial.println(F("# ready"));
  Serial.println(F("# komennot: T=taaraa kaikki, T1-T4=taaraa yksi, C=kalibraatio, V=vaihda tila"));
  Serial.println(F("# tila: VERBOSE (human-readable). Lahetä V vaihtaaksesi CSV-tilaan."));
}

void loop() {
  handleSerialCommands();

  if (millis() - lastSample < SAMPLE_INTERVAL_MS) return;
  lastSample = millis();

  float w[4];
  bool present[4];
  for (int i = 0; i < 4; i++) {
    w[i] = cells[i].is_ready() ? cells[i].get_units(1) : 0.0;
    present[i] = (w[i] > PRESENCE_THRESHOLD);
  }

  if (verboseMode) printVerbose(w, present);
  else printCSV(w, present);
}

void printVerbose(float w[4], bool present[4]) {
  // Aikaleima sekunteina, 1 desimaali
  char tbuf[12];
  dtostrf(millis() / 1000.0, 7, 1, tbuf);
  Serial.print(F("[t="));
  Serial.print(tbuf);
  Serial.print(F("s]  "));

  for (int i = 0; i < 4; i++) {
    char wbuf[10];
    dtostrf(w[i], 7, 2, wbuf);
    Serial.print(F("Cell"));
    Serial.print(i + 1);
    Serial.print(F(": "));
    Serial.print(wbuf);
    Serial.print(F(" g"));
    if (present[i]) Serial.print(F(" [LASI]"));
    else            Serial.print(F("       "));
    Serial.print(F("   "));
  }
  Serial.println();
}

void printCSV(float w[4], bool present[4]) {
  Serial.print(millis());
  for (int i = 0; i < 4; i++) {
    Serial.print(',');
    Serial.print(w[i], 2);
  }
  for (int i = 0; i < 4; i++) {
    Serial.print(',');
    Serial.print(present[i] ? 1 : 0);
  }
  Serial.println();
}

void handleSerialCommands() {
  if (!Serial.available()) return;
  char c = Serial.read();

  if (c == 'T') {
    delay(5);
    if (Serial.available()) {
      char n = Serial.read();
      int idx = n - '1';
      if (idx >= 0 && idx < 4) {
        cells[idx].tare(10);
        Serial.print(F("# tared cell "));
        Serial.println(idx + 1);
        return;
      }
    }
    for (int i = 0; i < 4; i++) cells[i].tare(10);
    Serial.println(F("# tared all"));
  }
  else if (c == 'C') {
    Serial.print(F("# calibration="));
    for (int i = 0; i < 4; i++) {
      Serial.print(CALIBRATION[i]);
      Serial.print(i < 3 ? ',' : '\n');
    }
  }
  else if (c == 'V') {
    verboseMode = !verboseMode;
    Se