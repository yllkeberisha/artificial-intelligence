# Detyra 1 — Social Golfers Problem

## Modelimi dhe reprezentimi

Jepen `g` grupe me nga `p` lojtarë dhe `w` javë; `n = g·p`. Lojtarët numërohen `0..n−1`. Variabla `X[t,i]` është grupi i lojtarit `i` në javën `t`, me domain `{0,...,g−1}`. Programi e ruan zgjidhjen si listë javësh; çdo javë ka `g` grupe me nga `p` lojtarë.

Kufizimet e forta janë: çdo lojtar paraqitet saktësisht një herë në javë; çdo grup ka `p` lojtarë; çdo çift lojtarësh është në të njëjtin grup më së shumti një herë. Një gjendje kërkimi është orar i pjesshëm. Një veprim shton një grup të lejueshëm. Gjendja përfundimtare ka `w` javë të plota.

## Objective function dhe landscape

Për `w` të fiksuar, synimi është një orar me **zero shkelje**. Për variantin maksimal, maksimizohet `w` duke respektuar kufizimet. Një funksion vlerësues për orarin kandidat është `f(S) =` numri i paraqitjeve shtesë të çifteve që luajnë bashkë; zgjidhja e vlefshme ka `f(S)=0`. DFS e heq degën sapo një çift përsëritet.

Nëse ndërrojmë dy lojtarë në orar, marrim një fqinj kandidat. Vlerat e `f` në këta fqinjë formojnë landscape. Numri i ndarjeve të papërpunuara për një javë është `n! / ((p!)^g · g!)`; për `w` javë është kjo vlerë në fuqinë `w`. Ky numër nuk merr parasysh kufizimin e çifteve. Programi e llogarit dhe afishon, bashkë me numrin real të nyjeve të vizituara nga DFS.

Çdo lojtar takon `p−1` lojtarë të rinj për javë, prandaj `w(p−1) ≤ n−1`. Për 32 lojtarë në 8 grupe nga 4, **kufiri i sipërm është 10 javë**. Orari i publikuar nga Aguado jep 10 javë dhe funksioni `validate` konfirmon se nuk ka çifte të përsëritura. Prandaj **maksimumi është saktësisht 10 javë**.

## DFS me backtracking

`dfs_schedule` e fikson javën e parë në grupe radhazi: çdo orar mund të riemërtohet në këtë formë. Pastaj zgjedh lojtarin më të vogël të pacaktuar dhe provon grupet që e përmbajnë. Çiftet e përdorura ruhen me bitmask. Kur një degë dështon, ndryshimet anulohen dhe provohet grupi tjetër. Kufiri i nyjeve dhe koha maksimale ndalojnë kërkimet e gjata; ndalimi raportohet si **rezultat i panjohur**, jo si provë pamundësie.

```powershell
python detyra1/social_golfers/social_golfers.py --groups 8 --size 4 --weeks 2 --method dfs
python detyra1/social_golfers/social_golfers.py --groups 8 --size 4 --weeks 10 --method reference
python detyra1/social_golfers/social_golfers.py --groups 8 --size 4 --weeks 9 --method construction
python detyra1/social_golfers/social_golfers.py --groups 4 --size 3 --weeks 4 --method dfs
```

Metoda `construction` prodhon një orar konkret 9-javor për 32 lojtarë duke përdorur nëntë familje të hapësirave afine mbi `GF(2)^5`. Në secilën javë grupet e ndajnë të gjithë bashkësinë e lojtarëve. Nënhapësirat kanë vetëm vektorin zero të përbashkët në çifte, prandaj asnjë çift lojtarësh nuk përsëritet. `validate` e kontrollon rezultatin drejtpërdrejt.

Metoda `reference` lexon orarin 10-javor të Alejandro Aguado, të paraqitur te [Social golfer problem](https://en.wikipedia.org/wiki/Social_golfer_problem) dhe të diskutuar në [artikullin për zgjidhjet kombinatorike](https://www.mdpi.com/2073-8994/18/2/269). Ky orar shërben si dëshmitar i optimumit; **nuk është rezultat i kërkimit DFS të programit**. DFS është implementimi i përgjithshëm i kërkuar, por kërkimi i papërpunuar për instancën 8–4–10 mund të jetë tepër i madh për kufijtë praktikë të programit.

## Kompleksiteti

DFS ka kohë eksponenciale në rastin më të keq. Në një nyje me `r` lojtarë të pacaktuar, provohen deri në `C(r−1,p−1)` grupe që përmbajnë lojtarin fiks. Memoria është `O(w·n + n²)` për orarin e pjesshëm dhe çiftet e përdorura.
