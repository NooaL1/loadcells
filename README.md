# MORTTI load cell -mittausmoduuli

Arduino Uno -pohjainen mittausyksikkö joka lukee neljää load cellia ja ohjaa neljää LED-strippiä. Tarkoitettu skumppaa kaatavan robottikäden lasinhavaitsemiseen, kaatomäärän valvontaan ja visuaaliseen palautteeseen.

## Mistä on kyse

Skumppaa kaatava robotti tarvitsee tietää milloin lasi on alla, kuinka paljon nestettä on jo kaadettu, ja milloin on aika lopettaa. MORTTI on tämän tehtävän silmät ja vaaka. Se ei tee mitään päätöksiä — se vain kertoo tietokoneelle painon kunkin neljän cellin päällä 10 kertaa sekunnissa, ja näyttää saman tiedon ihmissilmälle LED-strippinä jokaisen cellin reunassa.

Alla on Arduino Uno johon on kytketty:
- **4 load cellia** HX711-vahvistinmoduulien kautta — yksi per lasipaikka
- **4 LED-strippiä** (yhteensä 77 ledilliä) sarjaan yhdellä datalinjalla — yksi strippi per cell

Kun lasia ei ole, kaikilla strippeillä virtaa pohjalta ylöspäin amber-värisiä "kuplia" hidasta odotusanimaationa. Kun joku laittaa lasin cellille, sen strippi alkaa täyttyä led kerrallaan painon mukaan: yksi LED jokaista 10 grammaa kohti. Kun lasi viedään pois, animaatio palaa.

Tietokoneella pyörii erikseen logiikka joka lukee Arduinolta tulevaa dataa ja ohjaa robottikäden todellista kaatamista. Se ohjaus ei ole tässä reposssa.

## Kytkennät

![Kytkentäkaavio](skumppa_wiring.png)

### Load cellit + HX711

| HX711 | VCC | GND | DT | SCK | Load cell |
|-------|-----|-----|----|-----|-----------|
| #1    | 5V  | GND | D2 | D3  | cell #1   |
| #2    | 5V  | GND | D4 | D5  | cell #2   |
| #3    | 5V  | GND | D6 | D7  | cell #3   |
| #4    | 5V  | GND | D8 | D9  | cell #4   |

Load cell → HX711: Punainen=E+, Musta=E-, Vihreä=A+, Valkoinen=A-. Värit voivat vaihdella valmistajan mukaan, tarkista datalehti.

Yhteinen GND Arduinon, HX711-moduulien ja virtalähteen välille. Jos lukema tulee negatiivisena, A+/A- ovat keskenään väärin päin — voi korjata fyysisesti tai antamalla negatiivisen `CALIBRATION`-arvon. Tämän repon koodissa cellit 3 ja 4 on softassa käännetty.

### LED-stripit

Neljä WS2812B-strippiä sarjaan yhdellä datalinjalla:

| Strippi | LED-määrä | LED-indeksit |
|---------|-----------|--------------|
| #1      | 18        | 0–17         |
| #2      | 19        | 18–36        |
| #3      | 20        | 37–56        |
| #4      | 20        | 57–76        |

Yhteensä 77 LEDiä, datapinni **D11**.

**Cell → strippi -mappaus** on softassa käännetty (`CELL_TO_STRIP[4] = {3, 2, 1, 0}`) koska fyysisesti stripit 1↔4 ja 2↔3 olivat keskenään päittäin. Eli cell 1 ohjaa strippiä 4, cell 2 strippiä 3, jne.

**Virtalähde — TÄRKEÄ.** 77 LEDiä täydellä valkoisella vetää teoriassa 4–5 ampeeria, mikä on **paljon enemmän** kuin Arduinon 5V-pinnistä saa. Käytä erillistä 5V-virtalähdettä:
- 5V/3A wall adapter tai vastaava menee strippien VCC ja GND
- Stripin GND yhdistetään myös Arduinon GND:hen (yhteinen maa)
- Älä yritä syöttää strippejä Arduinon kautta — palaa regulaattori
- Suositeltavaa: 470 Ω vastus D11:n ja stripin DIN-pinnin välille (suojaa ekan LEDin sisäänoa staattiselta)
- Suositeltavaa: 1000 µF kondensaattori 5V:n ja GND:n välille stripin lähelle (pehmentää virtapiikkejä)

## Käyttöönotto

1. Asenna Arduino IDE Library Manageriin:
   - **HX711 Arduino Library** (Bogdan Necula / bogde)
   - **FastLED**
2. Avaa `skumppa_loadcells/skumppa_loadcells.ino`, flashaa Arduino Unolle
3. Avaa Serial Monitor 115200 baudilla
4. Kalibroi (alla)

## Kalibrointi

1. Lähetä `T` Serial Monitorissa → kaikki cellit nollautuvat
2. Aseta tunnetun painoinen esine cellille → kirjaa lukema `L[i]`
3. Toista joka cellille
4. Laske: `uusi_kerroin[i] = vanha_kerroin[i] × L[i] / oikea_paino`
5. Päivitä `CALIBRATION[]` ja flashaa uudelleen
6. Verifioi tuplapainolla — tuloksen pitäisi olla lineaarinen (~tuplaa)

Tämän repon koodissa kalibraatio on tehty 213 g referenssipainolla:

```cpp
float CALIBRATION[4] = {980.29, 743.53, -973.20, -1768.54};
```

Cell 3 ja 4 negatiivisia koska niissä A+/A- ovat keskenään ristissä.

## LED-logiikka

Stripit toimivat täysin painon mukaan, ilman erillisiä tilakoneita:

**Idle-tila (kaikki cellit alle 2 g):**
Kuplat-animaatio. Kullankeltaisia kuplia spawnautuu satunnaisesti strippien pohjalle ja "nousee" ylöspäin häipyen pyrstöjään. Hidas amber-hehku-aalto pohjalla.

**Painonäyttötila (joku cell yli 2 g):**
Idle-animaatio katoaa kaikilta strippeilta ja jokaisen cellin strippi näyttää painonsa: 1 LED jokaista 10 grammaa kohti, amber-värisenä. Kapattu stripin pituuteen, eli esim. 18-LED stripissä näkyy max 180 g.

Skaalaus säädettävissä `.ino`-tiedostossa:

```cpp
const float GRAMS_PER_LED = 10.0;
const float IDLE_THRESHOLD_G = 2.0;
#define BRIGHTNESS 100   // 0-255
```

## Sarjaprotokolla

Baudinopeus 115200. Kaksi tulostustilaa, vaihto `V`-komennolla:

**VERBOSE (oletus, ihmissilmälle):**
```
[t=  21.6s]  Cell1: 0.11 g          Cell2: -0.02 g          Cell3: 211.71 g [LASI]   Cell4: 1.89 g
```

**CSV (Pythonia varten):**
```
t_ms,c1_g,c2_g,c3_g,c4_g,p1,p2,p3,p4
12345,0.12,234.56,0.08,0.05,0,1,0,0
```

`p1..p4` ovat läsnäolobitit (1 jos paino > 5 g).

### Komennot (tietokone → Arduino)

| Komento | Toiminto |
|---------|----------|
| `T` | Taaraa kaikki cellit |
| `T1`–`T4` | Taaraa yksi cell |
| `C` | Tulosta nykyiset kalibraatiokertoimet |
| `V` | Vaihda VERBOSE / CSV -tila |

## Tiedostot

- `skumppa_loadcells/skumppa_loadcells.ino` — Arduino-koodi
- `skumppa_wiring.png` — kytkentäkaavio
- `make_wiring.py` — kaavion generointiskripti (matplotlib)
- `push.ps1` — git push -helperskripti

## Tila ja seuraavat askeleet

Toimii: load cell -mittaus, LED-stripit, idle-animaatio, painonäyttö.

Vielä puuttuu: tietokonepuolen logiikka (Python joka lukee sarjadataa, päättää milloin aloittaa/lopettaa kaato), robottikäden ohjausprotokolla.

Tunnetut ongelmat: cell 2:n herkkyys eroaa muista (~18 % alempi raakalukema kuin muilla samalla painolla). Kalibraatio korjaa yhden painon kohdalla, mutta lineaarisuus pitää tarkistaa eri painoilla.

## Lisenssi

MIT
