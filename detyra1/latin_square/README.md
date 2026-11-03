# Detyra 3 — Latin Square

## Modelimi dhe reprezentimi

Për hyrjen `n >= 1`, kërkohet një matricë `n × n` me simbolet `1..n`.
Variabla `X[r,c]` paraqet vlerën në rreshtin `r` dhe kolonën `c`, me
domain `{1, ..., n}`. Kufizimet kërkojnë që çdo rresht dhe çdo kolonë
të përmbajë secilin simbol saktësisht një herë.

Në kod, një gjendje është listë rreshtash të plotë. Rreshti i parë fiksohet
në `1,2,...,n`: çdo katror latin mund të riemërtohet sipas rreshtit të parë,
prandaj kjo nuk e heq mundësinë e gjetjes së zgjidhjes. Një veprim shton
një permutacion të `1..n` si rreshtin e radhës, vetëm nëse asnjë vlerë nuk
përsëritet në kolonën përkatëse. Gjendja përfundimtare ka `n` rreshta.

## Objective function

Minimizohet `f(S) = qelizat e paplotësuara + vlerat jashtë domain-it +
çiftet e barabarta në të njëjtin rresht + çiftet e barabarta në të njëjtën
kolonë`. Vlera `f(S)=0` tregon zgjidhje të vlefshme. Funksioni llogaritet
për vlerësimin e rezultatit; kërkimi i shmang konfliktet gjatë gjenerimit.

## Landscape

Dy gjendje janë fqinje kur e dyta shton një rresht të lejueshëm. Pas
fiksimit të rreshtit të parë, thellësia është `n-1` dhe faktori maksimal
i degëzimit është `n!`. Pa kufizimet e kolonave, numri i plotësimeve
është `(n!)^(n-1)`, ndërsa kufiri i sipërm i nyjeve të pemës është
`sum((n!)^d for d in 0..n-1)`. Këto janë kufij të hapësirës së kërkimit,
jo numri i zgjidhjeve të vlefshme. Për `n=5` dalin `120^4 = 207360000`
plotësime të papërpunuara dhe `209102521` nyje maksimumi. Programi shfaq
edhe nyjet e vizituara realisht.

## Algoritmet

- **Backtracking** provon rreshtat e lejueshëm në thellësi. Kur një degë
  dështon, e heq rreshtin dhe provon tjetrin.
- **IDDFS** ekzekuton DFS me kufi thellësie `0,1,...,n-1`. Në secilin
  iterim nis përsëri nga rreshti i parë. Kjo përsërit vizita, por përdor
  vetëm hapësirën e degës aktive. Të gjitha zgjidhjet janë në thellësi
  `n-1`; IDDFS demonstrohet si algoritëm i veçantë i kërkuar nga detyra.

Në rastin më të keq, backtracking viziton deri te kufiri i pemës më sipër;
IDDFS mund t'i rivizitojë nivelet në secilin iterim. Të dyja përdorin
`O(n²)` memorie për matricën, bashkësitë e kolonave dhe stack-un e kërkimit
(pa përfshirë numëruesit e mëdhenj të landscape). Arritja e `--max-nodes`
raportohet si rezultat **i panjohur**, jo si provë e pamundësisë.

## Ekzekutimi

Nga dosja `artificial-intelligence`:

```powershell
python detyra1/latin_square/latin_square.py 5 --method backtracking
python detyra1/latin_square/latin_square.py 5 --method iddfs
python detyra1/latin_square/latin_square.py 1
```

Rezultati për `n=5` përmban pesë rreshta; shembulli në përshkrimin e
detyrës paraqet vetëm katër. Çdo dalje e vlefshme mund të ndryshojë nga
ajo e shembullit.
