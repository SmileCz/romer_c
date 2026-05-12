# Review chyby ve vypoctu rychlosti svetla v `romer_c`

Datum kontroly: 2026-05-11

Repozitar: `https://github.com/AlanSpaceAudits/romer_c`

Lokalni kopie: `/Volumes/Development/Repositories/SpaceAudits/romer_c`

## Strucny zaver

V repozitari je zasadni metodicka chyba: kod se snazi odvozovat rychlost
svetla z casu zakrytu, ktere jsou v hlavni pipeline geometricke casy udalosti u
planety (`t_emits`), nikoli pozorovane casy na Zemi. Do techto casu neni
zahrnuta svetelna doba Zeme-satelit, takze z jejich rezidui nelze regresi proti
vzdalenosti Zeme-satelit merit `c`.

Kdyz repozitar pracuje s `event_jd_obs`, pak je tento cas podle vlastnich dat a
dokumentace vytvoren jako:

```text
event_jd_obs = event_jd_emit + R / c
```

Tedy `c` je do dat vlozeno predem. Takovy sloupec muze byt pouzit jako
simulace/diagnostika, ale ne jako nezavisle mereni rychlosti svetla.

Druha samostatna chyba je prevod smernice regrese na `c`:

```python
c_impl = 1.0 / (1.0 / C_TRUE + b)
```

Pokud je regresni smernice `b = dt/dR`, pak fyzikalne plati `b = 1/c` a
odpovidajici prevod je `c = 1/b`. Vzorec s `1/C_TRUE + b` dava smysl jen v
pripade, ze by `b` byla smernice rezidua po explicitnim odecteni modelu
`R/C_TRUE`. To v uvedenych pipeline neni obecne splneno; navic `C_TRUE` je
predem znama hodnota, ktera nema vstupovat do odhadu mereneho `c`.

## 1. Hlavni chyba v `src/multi_galilean_pipeline.py`

Relevantni radky:

- `src/multi_galilean_pipeline.py:44-53` detekuji vstup satelitu do stinu pouze ze
  Sun-Jupiter-Sat geometrie.
- `src/multi_galilean_pipeline.py:55-62` definuji funkci `shadow_signed_factory`,
  opet pro geometricky okamzik vstupu do stinu.
- `src/multi_galilean_pipeline.py:76-82` pomoci `brentq` upresnuji koreny a ukladaji
  je do `t_emits`.
- `src/multi_galilean_pipeline.py:85-86` pocitaji vzdalenost Zeme-satelit `R_km` v
  casech `t_emits`.
- `src/multi_galilean_pipeline.py:88-90` prevadeji `t_emits` na sekundy a z techto
  emisnich casu vytvareji rezidua.
- `src/multi_galilean_pipeline.py:98-99` regresuji rezidua proti `R_detr` a
  pocitaji `c_impl`.

Problemovy blok:

```python
# multi_galilean_pipeline.py:85-99
R_km = np.array([np.linalg.norm(interp(IJ, t) + interp(J, t) - interp(E, t)) * AU_KM
                 for t in t_emits])
n_arr = np.arange(len(t_emits)).astype(float)
t_emit_s = t_emits * 86400.0
P_s, T0_s = np.polyfit(n_arr, t_emit_s, 1)
resid_raw = t_emit_s - (T0_s + P_s * n_arr)

t_d = t_emits - t_emits[0]
poly_resid = np.polyfit(t_d, resid_raw, deg=2)
resid = resid_raw - np.polyval(poly_resid, t_d)
poly_R = np.polyfit(t_d, R_km, deg=2)
R_detr = R_km - np.polyval(poly_R, t_d)

b, a = np.polyfit(R_detr, resid, 1)
c_impl = 1.0 / (1.0 / C_TRUE + b)
```

Chyba je v tom, ze `t_emit_s` jsou casy emise/udalosti u Jupiteru. Svetelna
doba k Zemi by se pro pozorovany cas musela pridat:

```text
t_obs = t_emit + R(t_emit) / c
```

Pipeline ale v tomto miste pouziva `t_emit`, ne `t_obs`. Rezidua z
geometrickych emisnich casu mohou obsahovat orbitalni a efemeridove struktury,
ale nemohou primo nest Romeruv svetelny delay vuci Zemi, protoze pozorovaci
delay v nich neni.

Nasledek: regrese na `R_km` nemeri rychlost svetla, ale korelaci mezi
geometrickymi rezidui a geometrii Zeme-satelit.

## 2. Stejna chyba v `src/multi_planet_satellites.py`

Relevantni radky:

- `src/multi_planet_satellites.py:62-71` detekuji stin ze Sun-Parent-Sat geometrie.
- `src/multi_planet_satellites.py:76-89` upresnuji geometricke casy `t_emits`.
- `src/multi_planet_satellites.py:94-95` pocitaji `R_km` v casech `t_emits`.
- `src/multi_planet_satellites.py:97-99` vytvareji rezidua z `t_emit_s`.
- `src/multi_planet_satellites.py:106-107` regresuji rezidua proti vzdalenosti a
  pocitaji `c_impl`.

Problemovy blok:

```python
# multi_planet_satellites.py:94-107
R_km = np.array([np.linalg.norm(interp(IJ, t) + interp(J_vec, t) - interp(E, t)) * AU_KM
                 for t in t_emits])
n_arr = np.arange(len(t_emits)).astype(float)
t_emit_s = t_emits * 86400.0
P_s, T0_s = np.polyfit(n_arr, t_emit_s, 1)
resid_raw = t_emit_s - (T0_s + P_s * n_arr)
t_d = t_emits - t_emits[0]
poly_resid = np.polyfit(t_d, resid_raw, deg=2)
resid = resid_raw - np.polyval(poly_resid, t_d)
poly_R = np.polyfit(t_d, R_km, deg=2)
R_detr = R_km - np.polyval(poly_R, t_d)

b, a = np.polyfit(R_detr, resid, 1)
c_impl = 1.0 / (1.0 / C_TRUE + b)
```

Toto je stejny problem jako v galileovske pipeline, jen zobecneny na vice
planetarnich systemu. Kod nejdriv najde okamzik udalosti v soustave
Parent-Sat-Sun a potom se z techto emisnich casu pokusi vycist svetelnou dobu k
Zemi. To neni platny postup.

## 3. Chybny prevod smernice na `c`

V obou pipeline je pouzit tento prevod:

```python
c_impl = 1.0 / (1.0 / C_TRUE + b)
```

Konkretni radky:

- `src/multi_galilean_pipeline.py:98-99`
- `src/multi_planet_satellites.py:106-107`
- `src/build_notebook_04.py:360-361`

Pokud je model:

```text
residual_time = a + b * R
```

a `residual_time` obsahuje svetelnou dobu, pak:

```text
b = dt/dR = 1/c
c = 1/b
```

Vzorec:

```text
c = 1 / (1/C_TRUE + b)
```

odpovida jinemu modelu:

```text
b = 1/c_measured - 1/C_TRUE
```

To by platilo pouze tehdy, kdyby kod pred regresi explicitne odecetl od casu
modelovy delay `R/C_TRUE` a pak regresoval jen zbytkovy rozdil. V uvedenych
blocich ale `resid` vznikaji z linearniho/polynomialniho fitu casu udalosti,
nikoli jako `observed_time - R/C_TRUE`.

Prakticky dusledek: do odhadu `c` je vlozena predem znama konstanta
`C_TRUE = 299_792.458 km/s`. To zkresluje interpretaci vysledku.

## 4. Synteticky test je kruhovy

V `src/build_notebook_04.py` je synteticky dataset konstruovan s predem vlozenou
hodnotou `C_TRUE`.

Relevantni radky:

- `src/build_notebook_04.py:264-274` slovne popisuji, ze synteticky pozorovany cas
  je `t_obs = t_emit + R(t_emit) / c_CODATA`.
- `src/build_notebook_04.py:301-307` to implementuji.
- `src/build_notebook_04.py:337-345` popisuji pipeline vcetne vzorce
  `c_implied = 1 / (1/c_true + b)`.
- `src/build_notebook_04.py:350-361` tento postup implementuji.

Problemovy blok:

```python
# build_notebook_04.py:301-307
t_emit_jd = t_real_first + P_sid_d * np.arange(n_events)
R_km = np.array([
    np.linalg.norm(interp(IJ, t) + interp(J, t) - interp(E, t)) * AU_KM
    for t in t_emit_jd
])
light_delay_d = (R_km / C_TRUE) / 86400.0
t_obs_jd = t_emit_jd + light_delay_d
```

Tento test muze overit, ze algebra a fit dokazou vratit hodnotu, ktera byla do
syntetickych dat vlozena. Nemuze ale dokazat, ze realna pipeline meri rychlost
svetla z nezavislych pozorovani.

Jinymi slovy:

```text
vlozim C_TRUE -> vytvorim t_obs -> fituji c -> dostanu C_TRUE
```

To je self-test konstrukce, ne fyzikalni mereni.

## 5. Vlastni dokumentace potvrzuje vlozeni `c` do `event_jd_obs`

`README.md` rika:

- `README.md:11` definuje `event_jd_emit` jako jovicentricky cas imerze.
- `README.md:12` definuje `event_jd_obs` jako `emit + R/c`.
- `README.md:14` definuje `light_travel_s` jako observed minus emit.
- `README.md:18` definuje `expected_residual_s` jako hodnotu, kdyby jediny
  prispevek byl `R/c`.
- `README.md:26-27` samo uvadi, ze 17.22 min signal je spocitany vlozenim
  CODATA `c`, tedy neni merenim.

`docs/SUMMARY.txt` rika totiz stejnou vec:

- `docs/SUMMARY.txt:9-11` uvadi, ze signal `R/c` s CODATA je tautologie.
- `docs/SUMMARY.txt:45-47` uvadi, ze `t_obs - t_emit = R/c` je vlastnost kodu, ne
  dat.
- `docs/SUMMARY.txt:69-72` uvadi, ze synteticky test vlozil CODATA `c` do
  `t_obs` a fitter jej pouze invertoval zpet.

Toto je dulezite: samotny repozitar na nekolika mistech spravne rozpoznava
kruhovost `R/c` konstrukce, ale presto pak z takto vytvorenych nebo nevhodne
zvolenych casu odvozuje fyzikalni zaver.

## 6. Numericka kontrola z `data/romer_immersions.csv`

Z hlavniho CSV:

```text
event_jd_obs - event_jd_emit == light_travel_s
```

Kontrola na vsech radcich `data/romer_immersions.csv` dala maximalni chybu:

```text
0.0 s
```

To znamena, ze `light_travel_s` neni nezavisle pozorovana velicina. Je presne
rozdil mezi dvema sloupci, pricemz `event_jd_obs` je podle README definovan jako
`emit + R/c`.

Dalsi kontrola linearniho vztahu `light_travel_s` proti `R`:

```text
slope(light_travel_s vs R_km) = 3.335640965e-06 s/km
1 / C_TRUE                   = 3.335640952e-06 s/km
```

Tyto hodnoty jsou prakticky totozne. To opet potvrzuje, ze sloupec
`light_travel_s` byl vytvoren z `R/C_TRUE`.

Pro ilustraci jsem z `data/romer_immersions.csv` spocetl jednoduchou regresi rezidui
casu proti vzdalenosti:

```text
event_jd_emit:
  slope       = -3.426172481e-07 s/km
  1/slope     = -2,918,709 km/s
  repo vzorec =    334,110 km/s

event_jd_obs:
  slope       =  5.836884270e-07 s/km
  1/slope     =  1,713,243 km/s
  repo vzorec =    255,146 km/s
```

Tyto cisla nejsou navrzena jako finalni fyzikalni fit; jsou to diagnosticka
kontrola. Ukazuji ale dve veci:

1. Emisni casy (`event_jd_emit`) samy o sobe nedavaji svetelnou rychlost.
2. Pouzity repo-vzorec `1/(1/C_TRUE + b)` dava uplne jiny vysledek nez primy
   fyzikalni prevod `1/b`, protoze do odhadu pridava predem znamou hodnotu
   `1/C_TRUE`.

## 7. Proc vysledky typu 463,000 km/s nejsou dukaz proti CODATA

README uvadi:

- `README.md:52-54`: joint fit dava hodnoty okolo `462,876` az `475,772 km/s`.
- `README.md:57`: CODATA je podle chi-square scanu odmitnuta na `~6 sigma`.

Tyto zavery nejsou opodstatnene, protoze zavisi na chybne formulaci mereni:

1. Bud se pouzivaji geometricke casy udalosti (`t_emits`), ve kterych neni
   zahrnuta svetelna doba k Zemi.
2. Nebo se pouzivaji `event_jd_obs`, ktere jsou vytvoreny jako `emit + R/c` s
   predem zvolenym `c`.
3. Prevod smernice na `c` pouziva `C_TRUE`, takze odhad neni nezavisly.
4. Polynomialni detrending rezidui a vzdalenosti muze odstranit nebo zmenit
   cast hledaneho signalu; takovy postup vyzaduje jasny forward model a
   validaci, ne interpretaci kazde zbytkove korelace jako zmenu `c`.

Proto vysledky okolo `463,000 km/s` ukazuji spis chybne specifikovany model a
nevhodne zpracovani rezidui, nikoli fyzikalni rozpor s rychlosti svetla.

## 8. Jak by mel vypadat korektni model

Minimalni korektni forward model musi jasne rozlisit:

```text
t_emit[n] = T0 + P*n + orbitalni/efemeridove korekce
t_obs[n]  = t_emit[n] + R(t_emit[n]) / c
```

Pokud se ma `c` odhadovat, nesmi byt `t_obs` predem vytvoren s pevnym
`C_TRUE`. Model musi fitovat skutecne pozorovane casy udalosti, ne geometricke
efemeridove casy, a `c` musi byt volny parametr.

Zjednoduseny fit by mohl mit tvar:

```text
minimize over T0, P, c:
  t_observed[n] - (T0 + P*n + R(T0 + P*n)/c)
```

U realnych dat by navic bylo nutne resit:

- casovou skalu pozorovani,
- rozdil mezi topocentrickym a geocentrickym pozorovanim,
- korekce efemerid a orbitalni model satelitu,
- historicky zpusob urceni periody,
- ingress/egress definici a presnost casovani.

Bez techto kroku nelze z rezidui proti vzdalenosti delat tvrzeni o tom, ze
CODATA rychlost svetla je spatne.

## 9. Konkretni seznam mist s chybou

### `src/multi_galilean_pipeline.py`

- Radky `44-53`: detekce geometrickeho vstupu do stinu, ne pozorovaneho casu.
- Radky `76-82`: `t_emits` jsou koreny geometricke stinove funkce.
- Radky `85-86`: `R_km` je pocitano v emisnich casech.
- Radky `88-90`: rezidua jsou vytvorena z `t_emit_s`.
- Radky `98-99`: regrese a chybny prevod `c_impl = 1/(1/C_TRUE + b)`.

### `src/multi_planet_satellites.py`

- Radky `62-71`: detekce geometrickeho stinu.
- Radky `83-89`: vytvoreni `t_emits`.
- Radky `94-99`: rezidua jsou z emisnich casu, ne z pozorovanych casu.
- Radky `106-107`: chybny prevod smernice na `c_impl`.

### `src/build_notebook_04.py`

- Radky `241-252`: realne casy `t_io_real` a `t_eur_real` jsou emisni casy
  nalezene z geometrie; `R_*_real` je k nim jen pripoctena vzdalenost.
- Radky `264-274`: synteticky model explicitne definuje
  `t_obs = t_emit + R/c_CODATA`.
- Radky `301-307`: `C_TRUE` je vlozeno do syntetickych pozorovanych casu.
- Radky `337-345`: dokumentace pipeline popisuje podezrely vzorec
  `c_implied = 1 / (1/c_true + b)`.
- Radky `350-361`: implementace pipeline pouziva tento vzorec.

### `README.md` a `docs/SUMMARY.txt`

- `README.md:12`: `event_jd_obs` je definovan jako `emit + R/c`.
- `README.md:26-27`: prizna, ze signal s CODATA `c` je spocitany, ne mereny.
- `README.md:52-57`: presto z takove pipeline vyvozuje odmitnuti CODATA.
- `docs/SUMMARY.txt:9-11`: rika, ze `R/c` s vlozenym CODATA je tautologie.
- `docs/SUMMARY.txt:45-47`: rika, ze `t_obs - t_emit = R/c` je vlastnost kodu.
- `docs/SUMMARY.txt:69-72`: rika, ze synteticky test je kruhovy.

## Finalni hodnoceni

Chyba neni v jednotkach AU/km ani v hodnote konstanty `C_TRUE`. Chyba je v
definici merene veliciny a ve forward modelu.

Pipeline zamenuje:

```text
geometricky cas zakrytu u planety
```

za:

```text
pozorovany cas prichodu informace o zakrytu na Zemi
```

a dale pouziva prevod smernice, ktery do vysledku pridava predem znamou
hodnotu `C_TRUE`.

Zaver repozitare, ze data vedou k rychlosti svetla okolo `463,000 km/s` a
odmitaji CODATA, z tohoto kodu neplyne.
