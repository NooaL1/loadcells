#include <HX711.h>
#include <FastLED.h>

// HX711 pinnit: {DT, SCK} per cell
const uint8_t PINS[4][2] = {
  {2, 3},   // cell 1
  {4, 5},   // cell 2
  {6, 7},   // cell 3
  {8, 9}    // cell 4
};

// Kalibraatiokertoimet - kalibroitu 213g referenssipainolla.
// Cell 3 ja 4 negatiivisia koska A+/A- johdot ovat kytketty toisin pain.
float CALIBRATION[4] = {980.29, 743.53, -973.20, -1768.54};

// Kynnys jolla cell katsotaan "lasi paalla" (grammoina)
const float PRESENCE_THRESHOLD = 5.0;

// Lukunopeus
const unsigned long SAMPLE_INTERVAL_MS = 100;  // 10 Hz

// ===== LED-strippi (FastLED, WS2812B) =====
#define LED_PIN     11
#define LED_TOTAL   77   // 18 + 19 + 20 + 20
#define BRIGHTNESS  100  // 0-255

// Strippien fyysinen jarjestys data-linjalla
const uint16_t STRIP_LENS[4]    = {18, 19, 20, 20};
const uint16_t STRIP_OFFSETS[4] = {0, 18, 37, 57};

// Cell -> fyysinen strippi-indeksi.
// Stripit 1<->4 ja 2<->3 olivat keskenaan vaarinpain, korjataan softasta.
const uint8_t CELL_TO_STRIP[4] = {3, 2, 1, 0};

// LED-skaalaus: kuinka monta grammaa per LED
const float GRAMS_PER_LED = 10.0;

// Kun cellin paino alle taman, cell katsotaan tyhjaksi (idle-animaatiota varten)
const float IDLE_THRESHOLD_G = 2.0;

CRGB leds[LED_TOTAL];

const unsigned long LED_FRAME_MS = 33;  // ~30 fps

bool verboseMode = true;

HX711 cells[4];
unsigned long lastSample = 0;
unsigned long lastLEDFrame = 0;
float lastWeight[4] = {0, 0, 0, 0};

void setup() {
  Serial.begin(115200);
  while (!Serial) {}

  for (int i = 0; i < 4; i++) {
    cells[i].begin(PINS[i][0], PINS[i][1]);
    cells[i].set_scale(CALIBRATION[i]);
    cells[i].tare(10);
  }

  FastLED.addLeds<WS2812B, LED_PIN, GRB>(leds, LED_TOTAL);
  FastLED.setBrightness(BRIGHTNESS);
  FastLED.clear();
  FastLED.show();

  Serial.println(F("# ready"));
  Serial.println(F("# komennot: T=taaraa, T1-T4=taaraa yksi, C=kalibraatio, V=vaihda tila"));
}

void loop() {
  handleSerialCommands();

  if (millis() - lastSample >= SAMPLE_INTERVAL_MS) {
    lastSample = millis();

    float w[4];
    bool present[4];
    for (int i = 0; i < 4; i++) {
      w[i] = cells[i].is_ready() ? cells[i].get_units(1) : 0.0;
      present[i] = (w[i] > PRESENCE_THRESHOLD);
      lastWeight[i] = w[i];
    }

    if (verboseMode) printVerbose(w, present);
    else printCSV(w, present);
  }

  if (millis() - lastLEDFrame >= LED_FRAME_MS) {
    lastLEDFrame = millis();
    renderLEDs();
  }
}

void renderLEDs() {
  // Onko kaikki cellit tyhjia?
  bool allEmpty = true;
  for (int i = 0; i < 4; i++) {
    if (lastWeight[i] > IDLE_THRESHOLD_G) { allEmpty = false; break; }
  }

  if (allEmpty) {
    renderIdleAnimation();
  } else {
    renderWeightDisplay();
  }
  FastLED.show();
}

void renderWeightDisplay() {
  for (int i = 0; i < 4; i++) {
    uint8_t  s     = CELL_TO_STRIP[i];
    uint16_t start = STRIP_OFFSETS[s];
    uint16_t count = STRIP_LENS[s];

    // GRAMS_PER_LED grammaa per LED, kapattu stripin pituuteen.
    int16_t lit = (int16_t)(lastWeight[i] / GRAMS_PER_LED);
    if (lit < 0) lit = 0;
    if (lit > (int16_t)count) lit = count;

    for (uint16_t j = 0; j < count; j++) {
      if (j < lit) leds[start + j] = CHSV(30, 255, 220);  // amber
      else         leds[start + j] = CRGB::Black;
    }
  }
}

// Skumppakuplia: amber/kulta sparkle joka virtaa hitaasti ylos jokaisella stripilla.
// Lisaksi pohja-aaltoileva himmea hehku.
void renderIdleAnimation() {
  static unsigned long t0 = 0;
  static unsigned long lastBubbleSpawn = 0;
  unsigned long now = millis();

  // Pohjahimmennys joka framella - jattaa pyrstoja
  fadeToBlackBy(leds, LED_TOTAL, 18);

  // Hidas hehku-aalto pohjalle
  uint8_t wave = sin8(now / 30);
  uint8_t baseV = scale8(wave, 28);  // 0-28 brightness
  for (int i = 0; i < LED_TOTAL; i++) {
    CRGB add = CHSV(28, 255, baseV);
    leds[i] += add;
  }

  // Spawnaa kuplia ~50ms valein, satunnaisesti johonkin strippiin pohjalle
  if (now - lastBubbleSpawn > 50) {
    lastBubbleSpawn = now;
    if (random8() < 180) {
      uint8_t s = random8(4);
      uint16_t start = STRIP_OFFSETS[s];
      uint16_t count = STRIP_LENS[s];
      // Spawn pohjalle (alaosaan stripin)
      uint16_t pos = start + random8(count / 3);
      // Vari: amber tai kulta
      uint8_t hue = 25 + random8(15);
      leds[pos] += CHSV(hue, 200, 255);
    }
  }

  // Kuplien "nousu": shiftaa joka stripin pikselit ylospain hitaasti
  // Tehdaan se 4 framen valein etta ei ole liian nopea
  static uint8_t shiftCounter = 0;
  shiftCounter++;
  if (shiftCounter >= 4) {
    shiftCounter = 0;
    for (int s = 0; s < 4; s++) {
      uint16_t start = STRIP_OFFSETS[s];
      uint16_t count = STRIP_LENS[s];
      // Shiftaa ylospain (suurempaan indeksiin)
      for (int j = count - 1; j > 0; j--) {
        leds[start + j] = leds[start + j - 1];
      }
      // Pohjalle musta jos ei juuri spawnattu kuplaa
      // (annetaan fade hoitaa pohjan tyhjennys)
    }
  }
}

void printVerbose(float w[4], bool present[4]) {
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
    Serial.print(F("# tila vaihdettu: "));
    Serial.println(verboseMode ? F("VERBOSE") : F("CSV"));
  }
}
