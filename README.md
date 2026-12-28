# fisa-baterie

Score a storage application the way the published 2026 guide does, and list the hard stops before you promise a grant.

## Pe scurt

Clientul are deja panouri și te întreabă dacă bateria intră la AFM și pe câte puncte.

Îi ceri dacă e prosumator, câți kWh pune, valoarea proiectului, chimia, dacă bateria e nouă și dacă a mai primit bani publici pentru stocare.

Sesiunile se deschid și se închid. Plafoanele stau în JSON, nu în cod: la sesiunea următoare schimbi numerele, nu programul.

Subvenția este minimul dintre plafonul în lei, 75% din valoarea proiectului și lei pentru fiecare kWh. Restul îl pune clientul.

Punctele, maxim 100, vin din contribuția lui față de suma cerută (între 10 și 35), din kWh (până la 40, plin de la 15 kWh) și din 25 dacă nu a mai luat finanțare publică pe stocare.

Sub 10 kWh, plumb, baterie veche sau om care nu e deja prosumator: nu intră. Chimie neconfirmată: nu-i promite punctajul.

Primești blocajele în română, lângă cifră, ca să le spui la telefon fără să deschizi ghidul.

Nu e sfat fiscal și nu e ordonanța AFM. Confirmă ghidul înainte de dosarul real.

## Cum îl arăți

```bash
PYTHONPATH=src python -m fisa_baterie examples/sample.json
```

Tastezi `examples/sample.json`: 10 kWh, proiect 15.000, LFP, prosumator.

Înapoi vin `55` puncte și subvenția `11250` lei.

Îi spui să schimbe plafoanele din `config/default.json`, nu codul.

## Problem

A battery quote under the 2026 public programme is three caps applied at once, then a points formula on top. Sessions open and close, so the lei cap, the lei-per-kWh standard and the minimum size move. Last month's spreadsheet does not. The installer tells the client a number AFM will not pay, or refuses a file that would have scored.

The arithmetic is the published one and stays in the program. The session numbers do not: they live in `config/default.json`. The next call is an edit, not a fork. Romania is the shape this file ships with. Another firm reuses the same tool by changing that JSON.

## What you get

One JSON object on stdout. The strings inside it stay Romanian.

`eligible` is true only when `blocks` is empty. `blocks` lists the hard stops in plain Romanian. The score is still filled in, so you can show the client what the file would have been worth.

`subsidy` is the grant in lei. `own` is what the client pays. Both are rounded to two decimals. `points_own`, `points_kwh` and `points_prev` are the three published buckets. `points` is their sum. `own_warn` is true when the contribution formula, before the floor of 10, lands under 10. The points you show are still at least 10.

Subsidy is the minimum of three limits, which is the published 2026 rule:

- the lei cap (`max_subsidy`, 15.000 in the file shipped here);
- the grant share of the project (`grant_share`, 75% here);
- lei per installed kWh (`lei_per_kwh` times kWh, 1.500 lei/kWh here).

Own contribution is what remains of the project after that subsidy, and it is never below zero. A project of 0 or less does not crash: the scorer adds the block `Lipsește valoarea proiectului.` and still returns the other numbers. The CLI never calls the scorer without `project` present; a missing key is exit 2.

Points, out of 100:

- Own contribution, from 10 to 35. The raw score is `37.5 × (own / subsidy) − 2.5`, then raised to 10 and cut at 35. At one third of the sum asked from AFM, or less, the points sit on 10. Below one third the raw score is under 10, so `own_warn` is true even though the shown points stay at 10. You reach 35 when the client's own money is at least equal to the sum asked from AFM. If the subsidy is 0, the ratio is treated as 0 and `own_warn` is true.
- Capacity, from 0 to 40: `4 × kWh − 20`, not below 0, not above 40. 10 kWh is 20 points. 15 kWh is the full 40.
- Previous public funding for storage: 25 points when `previous_funding` is false, and 0 when the client already had that funding.

A file can be ineligible and still carry a score. These are the hard stops, and they do not change the formula: `prosumer` is false (not already a prosumer, in their own name, with a contract and a connection certificate); kWh is under `min_kwh`; chemistry is `lead` (lead is not eligible; the message names Li-ion, LiFePO4 or Na-ion); chemistry is `unknown` (do not promise the score until you have seen the datasheet); `new_battery` is false; `project` is 0 or negative. Only `lead` and `unknown` add a chemistry block. Any other chemistry string, including `lfp` in the sample, passes that check. There is no whitelist in the code.

The same rules, with a 15 kWh battery and a 30.000 lei project and no previous funding, reach 100 points: the cap binds at 15.000, own contribution equals the subsidy, and both the capacity bucket and the history bucket are full. That case is locked by the tests. It is not the sample below.

## Run

From the repo root, without installing:

```bash
PYTHONPATH=src python -m fisa_baterie examples/sample.json
PYTHONPATH=src python -m fisa_baterie < examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

`make run` prints the sample. `make test` runs the unit tests.

The input is one JSON object. These keys are required. A missing key is a bad input, not a zero: `kwh`, `project`, `prosumer`, `previous_funding`, `chemistry`, `new_battery`. `false` and `0` count as present. `kwh` and `project` are numbers. `prosumer`, `previous_funding` and `new_battery` are booleans. `chemistry` is a string.

Config is the first file that exists: `--config PATH`, then `./config/default.json`, then `config/default.json` beside a source checkout. After `pip install .`, run from the repo root, or pass `--config`. Stdlib only. Python 3.11+. No account, no server.

## Configure

Session caps live in `config/default.json`. When a session opens or closes, edit this file. Do not fork the scoring.

| Key | What it does |
| --- | --- |
| `max_subsidy` | Absolute cap on the grant, in lei. Shipped as `15000`. The subsidy cannot exceed this, even if 75% of the project and the lei-per-kWh standard are higher. |
| `lei_per_kwh` | Standard cost, lei per installed kWh, VAT included. Shipped as `1500`. The subsidy cannot exceed `lei_per_kwh` × kWh. Lei above that standard stay in the client's own contribution. |
| `grant_share` | Fraction of the project value the grant may cover. Shipped as `0.75`, that is 75%. The subsidy cannot exceed `grant_share` × project. |
| `min_kwh` | Minimum storage size, in kWh. Shipped as `10`. Below this the file is blocked (`eligible` false) with the Romanian line that it does not qualify. The points are still computed. |

Those four keys are the whole file. A key this program does not read is ignored.

## Example

`examples/sample.json` is a 10 kWh LiFePO4 file, project 15.000 lei, already a prosumer, new battery, no previous storage funding. The subsidy is the minimum of 15.000, 75% of 15.000 (11.250) and 1.500 × 10 (15.000), so 11.250. Own contribution is 3.750, exactly one third of the grant, so the contribution bucket sits on 10, not under it (`own_warn` is false). Capacity is `4 × 10 − 20` = 20. No previous funding adds 25. Total 55.

Input, `examples/sample.json`:

```json
{
  "kwh": 10,
  "project": 15000,
  "prosumer": true,
  "previous_funding": false,
  "chemistry": "lfp",
  "new_battery": true
}
```

Output, `examples/sample.out.json`, produced by this tool:

```json
{
  "eligible": true,
  "blocks": [],
  "subsidy": 11250.0,
  "own": 3750.0,
  "points_own": 10,
  "points_kwh": 20.0,
  "points_prev": 25,
  "points": 55.0,
  "own_warn": false
}
```

Whole lei still print with `.0` because the money fields are rounded to two decimals and the capacity points are computed from a kWh float. `55.0` is 55 points.

## Deploy

From the repo root, into a virtualenv:

```bash
python -m venv .venv
source .venv/bin/activate
pip install .
fisa-baterie examples/sample.json
```

Image, same config baked in from the build context. The process starts as `fisa-baterie`:

```bash
docker build -t fisa-baterie .
docker run --rm fisa-baterie examples/sample.json
```

No third-party Python packages. `pip install .` only needs setuptools to build the package.

Deploying this for a paying client needs a commercial license; evaluation and private customization are free. See LICENSE.

## Exit codes

| Code | Stream | Meaning |
| --- | --- | --- |
| 0 | stdout | The result JSON, and nothing else. |
| 2 | stderr | Bad input. One JSON object, `{"error":"..."}`, and no traceback. |

Exit 2 covers JSON that does not parse, a JSON value that is not an object, an unreadable file, and any missing required field (`kwh`, `project`, `prosumer`, `previous_funding`, `chemistry`, `new_battery`). A complete file that fails a hard stop is still exit 0, with `eligible` false and Romanian text in `blocks`. A config that is missing or is not JSON is also exit 2, with `error` set, so a bad path does not dump a stack trace.

## What this is not

Not legal advice, not tax advice, and not the AFM ordinance. It does not open a session, file a dossier, or promise that the client will be paid. It applies the published 2026 scoring rules to the numbers you type, using the caps you keep in JSON. Confirm the current guide before a real file. Not a stamped electrical design.

## Suită

- [fisa-apel](https://github.com/martinuke0/fisa-apel)
- [fisa-oferta](https://github.com/martinuke0/fisa-oferta)
- [fisa-baterie](https://github.com/martinuke0/fisa-baterie)
- [fisa-dosar](https://github.com/martinuke0/fisa-dosar)
- [fisa-compat](https://github.com/martinuke0/fisa-compat)
- [fisa-teren](https://github.com/martinuke0/fisa-teren)
- [fisa-an](https://github.com/martinuke0/fisa-an)
- [fisa-mesaj](https://github.com/martinuke0/fisa-mesaj)
- [fisa-service](https://github.com/martinuke0/fisa-service)
- [fisa-lucrari](https://github.com/martinuke0/fisa-lucrari)
