# Rezultatet e matjeve

Pozita: `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1`

Vlerësimi është në pion (centipion/100) nga perspektiva e të Bardhës: pozitiv = avantazh i të Bardhës, negativ = avantazh i të Zezës.

## E Bardha në lëvizje

| Thellësia | Algoritmi | Nyje të eksploruara | Koha (ms) | Lëvizja më e mirë | Vlerësimi | Variacioni kryesor (PV) |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 9 | 3.1 | Qxd5 | +10.13 | 1. Qxd5 |
| 1 | Alpha-Beta | 9 | 3.7 | Qxd5 | +10.13 | 1. Qxd5 |
| 2 | MiniMax | 214 | 59.5 | Qxd5 | +10.07 | 1. Qxd5 g5 |
| 2 | Alpha-Beta | 25 | 6.2 | Qxd5 | +10.07 | 1. Qxd5 g5 |
| 3 | MiniMax | 4,547 | 1,380.1 | Qxd5 | +10.59 | 1. Qxd5 f6 2. Qf7+ |
| 3 | Alpha-Beta | 140 | 27.0 | Qxd5 | +10.59 | 1. Qxd5 f6 2. Qf7+ |
| 4 | MiniMax | 109,986 | 30,038.3 | Qxd5 | +10.05 | 1. Qxd5 f5 2. Qe5+ Kh6 |
| 4 | Alpha-Beta | 526 | 121.6 | Qxd5 | +10.05 | 1. Qxd5 f5 2. Qe5+ Kh6 |

### Përmirësimi nga Alpha-Beta

| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Ulja e nyjeve | Përshpejtimi (koha) | Prerje | E njëjta lëvizje & vlerë |
|---|---:|---:|---:|---:|---:|---|
| 1 | 9 | 9 | 0.0% | 0.8× | 0 | Po |
| 2 | 214 | 25 | 88.3% | 9.6× | 7 | Po |
| 3 | 4,547 | 140 | 96.9% | 51.1× | 13 | Po |
| 4 | 109,986 | 526 | 99.5% | 247.0× | 168 | Po |

## E Zeza në lëvizje

| Thellësia | Algoritmi | Nyje të eksploruara | Koha (ms) | Lëvizja më e mirë | Vlerësimi | Variacioni kryesor (PV) |
|---|---|---:|---:|---|---:|---|
| 1 | MiniMax | 29 | 7.5 | Qxf3+ | -10.00 | 1... Qxf3+ |
| 1 | Alpha-Beta | 29 | 7.6 | Qxf3+ | -10.00 | 1... Qxf3+ |
| 2 | MiniMax | 508 | 155.7 | Qg5+ | +0.47 | 1... Qg5+ 2. Kf1 |
| 2 | Alpha-Beta | 90 | 21.8 | Qg5+ | +0.47 | 1... Qg5+ 2. Kf1 |
| 3 | MiniMax | 12,720 | 3,607.2 | Qxd4 | -2.67 | 1... Qxd4 2. Kh3 Qxf2 |
| 3 | Alpha-Beta | 661 | 178.9 | Qxd4 | -2.67 | 1... Qxd4 2. Kh3 Qxf2 |
| 4 | MiniMax | 289,748 | 87,162.3 | Qxd4 | -0.82 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |
| 4 | Alpha-Beta | 1,929 | 435.0 | Qxd4 | -0.82 | 1... Qxd4 2. Kh3 Qd7+ 3. Qf5 |

### Përmirësimi nga Alpha-Beta

| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Ulja e nyjeve | Përshpejtimi (koha) | Prerje | E njëjta lëvizje & vlerë |
|---|---:|---:|---:|---:|---:|---|
| 1 | 29 | 29 | 0.0% | 1.0× | 0 | Po |
| 2 | 508 | 90 | 82.3% | 7.2× | 25 | Po |
| 3 | 12,720 | 661 | 94.8% | 20.2× | 61 | Po |
| 4 | 289,748 | 1,929 | 99.3% | 200.4× | 690 | Po |

![Nyjet e eksploruara](nodes.png)

![Koha e ekzekutimit](time.png)
