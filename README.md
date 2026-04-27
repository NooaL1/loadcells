# Skumppa-robotti — load cell -mittausmoduuli

Arduino Uno -pohjainen mittausyksikkö joka lukee neljää load cellia ja striimaa painot tietokoneelle. Tarkoitettu skumppaa kaatavan robottikäden lasinhavaitsemiseen ja kaatomäärän valvontaan.

## Idea

Robotti kaataa skumppaa lasiin. Lasi asetetaan yhdelle neljästä load cellistä → tietokone havaitsee painon noususta että lasi on paikallaan ja käskee robotin aloittaa kaadon. Kun paino saavuttaa tavoitearvon, tietokone käskee lopettaa.

Arduinon vastuulla on **vain** mittaus ja datan välitys. Päätöksenteko tehdään tietokoneella.

## Kytkennät

![Kytkentäkaavio](skumppa_wiring.png)

| HX711 | VCC | GND | DT | SCK | Load cell |
|-------|-----|-----|----|----|-----------|
| #1    | 5V  | GND | D2 | D3 | cell #1   |
| #2    | 5V  | GND | D4 | D5 | cell #2   |
| #3    | 5V  | GND | D6 | D7 | cell #3   |
| #4    | 5V  | GND | D8 | D9 | cell #4   |

Load cell → HX711: Punainen=E+, Musta=E-, Vihreä=A+, Valkoinen=A-. Värit voivat vaihdella valmistajan mukaan.

Yhteinen GND Arduinon, HX711-moduulien ja virtalähteen välille. Jos lukema tulee negatiivisena, A+/A- ovat keskenään väärin päin — voi korjata fyysisesti tai antamalla negatiivisen `CALIBRATION`-arvon.

## Käyttöönotto

1. Asenna Arduino IDE Library Manageriin **HX711 Arduino Library** (Bogdan Necula / bogde)
2. Avaa `skumppa_loadcells/skumppa_loadcells.ino`, flashaa
3. Avaa Serial Monitor 115200 baudilla
4. Kalibroi (alla)

## Kalibrointi

1. Lähetä `T` → kaikki cellit nollautuvat
2. Aseta tunnetun painoinen esine cellille → kirjaa lukema `L[i]`
3. Toista joka cellille
4. Laske: `uusi_kerroin[i] = vanha_kerroin[i] × L[i] / oikea_paino`
5. Päivitä `CALIBRATION[]` ja flashaa
6. Verifioi tuplapainolla — tuloksen pitäisi olla lineaarinen

Tämän repon koodissa kalibraatio on tehty 211 g referenssipainolla:

```cpp
float CALIBRATION[4] = {999.05, 904.98, -1021.14, -1802.39};
```

Cell 3 ja 4 negatiivisia koska niissä A+/A- ovat ristissä.

## Sarjaprotokolla

Baudinopeus 115200. Kaksi tulostustilaa, vaihto `V`-komennolla:

**VERBOSE (oletus):**
```
[t=  21.6s]  Cell1: 0.11 g  Cell2: -0.02 g  Cell3: 211.71 g [LASI]  Cell4: 1.89 g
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
- `make_wiring.py` — kaavion generointiskripti

## Lisenssi

MIT
