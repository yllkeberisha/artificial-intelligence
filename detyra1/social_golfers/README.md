# Detyra 1 — Social Golfers Problem

32 lojtarë golfi luajnë një herë në javë, në 8 grupe me nga 4 lojtarë. Për sa javë mund të luajnë pa u takuar ndonjë çift lojtarësh më shumë se një herë në të njëjtin grup?

Në përgjithësi, kërkojmë të planifikojmë `n = g × p` lojtarë në `g` grupe me nga `p` lojtarë për `w` javë.

Shembull i një jave të vlefshme:

| Java | Grupi 1 | Grupi 2 | Grupi 3 | Grupi 4 | Grupi 5 | Grupi 6 | Grupi 7 | Grupi 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0,1,2,3 | 4,5,22,23 | 6,7,20,21 | 8,25,26,27 | 9,10,11,24 | 12,13,15,30 | 14,28,29,31 | 16,17,18,19 |

## 1. Analiza teorike: sa javë mund të luajnë dhe pse?

Le të jenë `w` numri i javëve, `g` numri i grupeve, `p` numri i lojtarëve në grup dhe `n = g × p` numri total i lojtarëve. Supozojmë `g ≥ 1` dhe `p ≥ 2`, sikurse implementimi.

Çdo lojtar takon `p−1` lojtarë të tjerë brenda një jave. Meqë nuk lejohen përsëritje, pas `w` javësh ai duhet të ketë takuar `w(p−1)` lojtarë të ndryshëm. Gjithsej ka vetëm `n−1` lojtarë të tjerë, prandaj:

$$w(p-1)\leq n-1 \quad\Longrightarrow\quad w\leq\left\lfloor\frac{n-1}{p-1}\right\rfloor.$$

Për 32 lojtarë në 8 grupe me nga 4:

$$w\leq\left\lfloor\frac{32-1}{4-1}\right\rfloor=\left\lfloor\frac{31}{3}\right\rfloor=10.$$

**Pra, mund të luajnë më së shumti 10 javë.** Në 10 javë secili lojtar do të takonte 30 lojtarë të ndryshëm; në 11 javë do t'i duheshin 33, megjithëse janë vetëm 31 të tjerë. Kjo provon se 11 javë janë të pamundura. Për të provuar që maksimumi është pikërisht 10, duhet edhe një orar i vlefshëm me 10 javë: kufiri i sipërm, i vetëm, nuk provon arritshmërinë e tij.

### Llogaritja përmes çifteve

Numri i mënyrave për të zgjedhur `y` elemente nga `x` është:

$$\binom{x}{y}=\frac{x!}{y!(x-y)!}.$$

Çdo grup prodhon `C(p,2)` çifte. Në një javë kemi `g C(p,2)` takime çiftesh, ndërsa gjithsej ekzistojnë `C(n,2)` çifte të ndryshme. Kushti i nevojshëm është:

$$wg\binom{p}{2}\leq\binom{n}{2}.$$

Duke përdorur `n = gp`, marrim sërish `w(p−1) ≤ n−1`.

| Javët | Takimet e çifteve | Çiftet në dispozicion | Përfundimi nga kufiri |
| --- | --- | --- | --- |
| 4 | `4 × 8 × 6 = 192` | `C(32,2) = 496` | Nuk përjashtohet; nevojitet orar i vlefshëm |
| 10 | `10 × 8 × 6 = 480` | `496` | Nuk përjashtohet; nevojitet orar i vlefshëm |
| 11 | `11 × 8 × 6 = 528` | `496` | E pamundur, sepse `528 > 496` |

Për më shumë se një javë nevojitet edhe **`p ≤ g`**. Të gjithë `p` lojtarët e një grupi duhet të kalojnë në grupe të ndryshme javën pasuese; për këtë duhen të paktën `p` grupe. Këto kushte janë të nevojshme, por nuk mjaftojnë vetë për të garantuar një zgjidhje për çdo konfigurim.

## 2. Modelimi i problemit

Problemin e modelojmë si problem të përmbushjes së kufizimeve (CSP). Kërkojmë një orar me `w` javë, ku:

1. Çdo javë përmban saktësisht `g` grupe.
2. Çdo grup ka saktësisht `p` lojtarë.
3. Çdo lojtar merr pjesë saktësisht një herë në çdo javë.
4. Çdo çift lojtarësh paraqitet bashkë në më së shumti një grup gjatë gjithë orarit.

Gjendja fillestare konceptuale është orari bosh. Një gjendje gjatë kërkimit përmban javët e përfunduara, grupet e javës aktuale dhe çiftet tashmë të përdorura. Një veprim shton një grup të vlefshëm nga lojtarët ende të pacaktuar atë javë. Kur java plotësohet, kërkimi vazhdon në javën tjetër. Gjendja qëllim përmban `w` javë të plota që plotësojnë të gjitha kufizimet.

## 3. Reprezentimi i problemit: variablat dhe domain-i

Bashkësia e lojtarëve është:

$$P=\{0,1,\ldots,n-1\}.$$

**Variabla:** `X[t,k]` përfaqëson grupin `k` të javës `t`. 

**Domain-i:** Bashkësia e të gjitha nënbashkësive me `p` lojtarë:

$$D=\{A\subseteq P:|A|=p\}.$$

**Kushtëzimet:** Për çdo javë, grupet janë pa mbivendosje dhe bashkimi i tyre është `P`. Për çdo çift lojtarësh, numri i grupeve në gjithë orarin ku ata paraqiten bashkë është më së shumti një. Ky është përshkrimi matematikor; algoritmi i implementuar është DFS me backtracking pa heuristika.

## 4. Objective function

Objektivi është të maksimizohet numri i javëve të vlefshme:

$$\max W$$

nën kufizimet e përshkruara më sipër. Për një numër të fiksuar `w`, detyra është të gjendet një orar me `w` javë pa shkelje.

Për një orar të vlefshëm `S`, funksioni objektiv është `f(S) = |S|`, ku `|S|` është numri i javëve të plota. Synojmë të gjejmë orarin me vlerën më të madhe të këtij funksioni. Për rastin `g = 8, p = 4`, kufiri teorik i nxjerrë më sipër është 10 javë.

Programi, si parazgjedhje, synon këtë kufi dhe ruan orarin më të gjatë të gjetur. Ky objektiv nuk përdoret si heuristikë për renditjen e degëve. Gjetja e një orari me 10 javë do të provonte maksimumin. Nëse kërkimi ndërpritet nga kufiri kohor ose i nyjeve, rezultati është vetëm më i miri i gjetur, jo domosdoshmërisht maksimumi.

## 5. Landscape: hapësira e kërkimit

Këtu me landscape përshkruajmë hapësirën e orareve kandidate. Nuk përdorim kërkim lokal ose funksion heuristik.

Nëse grupet konsiderohen të etiketuara, numri i ndarjeve për një javë është:

$$\binom{n}{p}\binom{n-p}{p}\cdots\binom{p}{p}=\frac{n!}{(p!)^g}.$$

Në këtë problem renditja e grupeve nuk ndryshon orarin. Për të shmangur numërimin e të njëjtës ndarje `g!` herë, marrim:

$$L=\frac{n!}{(p!)^g g!}.$$

Për 32 lojtarë:

$$L=\frac{32!}{(4!)^8 8!}=59\,287\,247\,761\,257\,140\,625.$$

Për `w` javë të renditura, hapësira bruto është:

$$L^w.$$

Për shembull, për 7 javë është:

$$\left(59\,287\,247\,761\,257\,140\,625\right)^7.$$

Kjo llogaritje ende përfshin orare me çifte të përsëritura ndërmjet javëve. DFS refuzon grupet e pavlefshme dhe shmang renditjet ekuivalente të grupeve. Prandaj numri real i nyjeve të vizituara ndryshon nga madhësia bruto e hapësirës. Funksioni `landscape()` llogarit `L` dhe `L^w`.

## 6. Implementimi: Depth First Search (DFS) me Backtracking

Implementimi ndodhet në [social_golfers.py](social_golfers.py), te funksioni `dfs_schedule()`.

1. Fikson javën e parë në grupe radhazi. Kjo është e lejueshme sepse lojtarët mund të riemërtohen në çdo zgjidhje që java e parë të marrë këtë formë.
2. Zgjedh lojtarin më të vogël të pacaktuar në javën aktuale dhe provon grupet që e përmbajnë, në rend numerik fiks. Kjo shmang provimin e të njëjtës ndarje me renditje të ndryshme grupesh.
3. Kontrollon që çiftet në grup të mos jenë përdorur. `extend_group()` ndërton kombinimet duke refuzuar çiftet e pavlefshme gjatë ndërtimit.
4. Shton grupin, regjistron çiftet dhe zbret në degën pasuese të pemës së kërkimit.
5. Kur java plotësohet, e ruan dhe vazhdon në javën tjetër.
6. Kur një degë dështon, heq grupin dhe çiftet e tij dhe provon zgjedhjen tjetër. Kthimi prapa mund të ndryshojë edhe javët e mëparshme.
7. Përfundon kur arrin javët e kërkuara, shteron kërkimin ose arrin kufirin e kohës/nyjeve.

Nuk përdoren MRV, forward checking, renditje heuristike, përzierje e rastësishme, konstruktime algjebrike ose orare të gatshme. Kontrollet e çifteve verifikojnë vlefshmërinë e grupit që po ndërtohet.

Ky implementim nuk paraqet një algoritëm të veçantë Depth Limited Search. `--timeout` kufizon sekondat dhe `--max-nodes` numrin e nyjeve; këto nuk janë kufij të thellësisë.

### Ekzekutimi

Komandat ekzekutohen nga dosja `social_golfers`:

```powershell
# Synon kufirin teorik, me kufijtë standardë të kërkimit
python .\social_golfers.py

# Kërkon dy javë
python .\social_golfers.py --weeks 2

# Kërkon shtatë javë, deri në 5 minuta ose 10 milionë nyje
python .\social_golfers.py --weeks 7 --timeout 300 --max-nodes 10000000

```

Kufijtë standardë janë 30 sekonda dhe 1 milion nyje. Rritja e tyre nuk garanton gjetjen e numrit të kërkuar të javëve.

### Verifikimi dhe rezultatet

Funksioni `validate()` kontrollon madhësitë e grupeve, pjesëmarrjen e çdo lojtari saktësisht një herë në javë dhe mungesën e çifteve të përsëritura.

Në testimin e implementimit aktual, kërkimi për 2 javë dha `Valid: True`, me 9 nyje të vizituara. Një ekzekutim me objektiv 10 javë dhe kufi kohor 5 sekonda gjeti 5 javë të vlefshme. Ky rezultat dëshmon një orar me 5 javë; nuk provon maksimumin. Numri i nyjeve të vizituara brenda një kufiri kohor varet nga kompjuteri.

### Kompleksiteti kohor

Me `r` lojtarë ende të pacaktuar, algoritmi fikson lojtarin më të vogël dhe zgjedh `p−1` shokët e tij. Numri maksimal i grupeve kandidate në atë hap është:

$$b(r)=\binom{r-1}{p-1}.$$

Një kufi i përgjithshëm për faktorin e degëzimit është `b = C(n−1,p−1)`. Meqë java e parë fiksohet, mbeten `d = (w−1)g` vendosje grupesh. Për `b > 1`, pema e zgjedhjeve ka deri në `O(b^d)` nyje; kalimet ndërmjet javëve nuk ndryshojnë natyrën eksponenciale të kërkimit.

Ka edhe punë për gjenerimin e kandidatëve. Në një thirrje, një kufi konservativ për numrin e prefikseve të grupeve që mund të shqyrtohen është:

$$A=\sum_{k=0}^{p-1}\binom{n-1}{k}.$$

Filtrimi i listave për secilin prefiks kushton deri në `O(n)`. Regjistrimi dhe zhbërja e çifteve të një grupi kushtojnë `O(p²)`, krijimi i listës së lojtarëve të mbetur `O(n)`, ndërsa kopjimi i orarit më të mirë deri në `O(wn)`. Një kufi i sipërm konservativ, duke i trajtuar operacionet mbi bitmask si konstante, është:

$$T=O\left((nA+p^2+wn)\sum_{i=0}^{d}b^i\right).$$

Për `b > 1`, kjo bëhet `O((nA+p²+wn)b^d)`. Formula me shumën mbulon edhe rastin `b = 1`. Ky është kufi i gjerë i rastit më të keq, jo parashikim i kohës praktike. Kontrollet e çifteve eliminojnë shumë degë, por nuk e heqin rritjen kombinatorike. Për `n = 32, p = 4`, kufiri i degëzimit është `C(31,3) = 4495`; për objektiv 10 javë kemi `d = 72` vendosje grupesh pas javës së parë.

Në Python, bitmask përdor numra të plotë me gjatësi të ndryshueshme. Për `n` të madh, operacionet mbi ta varen edhe nga numri i fjalëve makinerike që duhen për `n` bitë; prandaj supozimi i kostos konstante është thjeshtim i analizës.

### Kompleksiteti hapësinor

DFS ruan vetëm degën aktive, por ky implementim mban edhe listat e kandidatëve të gjeneratorëve të pezulluar:

| Struktura | Hapësira |
| --- | --- |
| `used`: `n` bitmask me deri në `n` bitë secila | `O(n²)` bitë |
| `schedule` dhe `best` | `O(wn)` referenca/identifikues |
| Kornizat aktive të `search()` | `O(wg)` korniza |
| Listat e kandidatëve dhe prefikset e `extend_group()` | Deri në `O(pn)` referenca për vendosje aktive grupi |
| Çiftet e grupit për zhbërje | `O(p²)` për vendosje aktive grupi |

Me deri në `O(wg)` vendosje aktive, një kufi konservativ për të dhënat ndihmëse është `O(wg(pn+p²)+wn)` fjalë/referenca, krahas `O(n²)` bitëve të historikut. Meqë `p ≤ n` dhe `gp = n`, pjesa e referencave thjeshtohet në **`O(wn²)`**. Ky kufi përfshin listat e përkohshme të kodit konkret; vetëm orari dhe historiku do të kërkonin më pak memorie. Nuk ruhet e gjithë pema eksponenciale e kërkimit.
