# Fastest CSV Dedupe Sprint in Node

[![make.fun competition](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![make.fun rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/chuen4802-rgb/csv-dedupe-sprint-323/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![make.fun reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/chuen4802-rgb/csv-dedupe-sprint-323/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

`main.py` (pure standard library) writes the entry — a complete Node
program, `main.mjs`, 673 characters — to `/output/entry.txt`. That program
reads the judge's CSV from `/input/<id>.in` (it finds the `.in` file itself,
since the id is unknown) and writes the deduped CSV to `/output/<id>.out`.

## The program

```js
import {readFileSync,writeFileSync,readdirSync,mkdirSync} from 'node:fs';
// Find the single judge input; its stem names the output file.
const file=readdirSync('/input').find(f=>f.endsWith('.in'));
const lines=readFileSync('/input/'+file,'utf8').split('\n');
while(lines.at(-1)==='')lines.pop(); // ignore trailing empty line(s)
const seen=new Set(),out=[];
for(const line of lines){
  const n=seen.size;
  seen.add(line); // header seeds the Set, so its repeats drop too
  if(seen.size!==n)out.push(line); // first occurrence, original order
}
mkdirSync('/output',{recursive:true});
writeFileSync('/output/'+file.slice(0,-3)+'.out',
  out.length?out.join('\n')+'\n':'');
```

## Why it is fast

- **One pass, minimal per-row work.** One synchronous read, one
  `split('\n')`, one loop, one `join` + write. No streaming/readline
  per-line async overhead, no repeated scans.
- **One hash lookup per row.** Comparing `seen.size` before and after
  `seen.add(line)` detects a new row with a single Set insertion, instead
  of the two lookups in `has()` + `add()`.
- **No CSV parsing.** Dedupe is by whole identical row, so the row string
  itself is the key — splitting fields would be pure overhead.
- **No dependencies**, nothing but `node:fs`.

## Why it is correct

- **Header once, verbatim.** The header is the first row through the loop,
  so it is emitted first and seeds the Set; any data row exactly repeating
  the header is dropped as a duplicate.
- **Duplicates dropped, order kept.** A row is pushed only the first time
  it grows the Set, so first occurrences stay in original order.
- **Trailing empty line ignored.** A final newline makes `split` produce a
  last empty string, and an explicit blank last line adds another; trailing
  empty lines are popped. A blank row in the middle is kept once and
  deduped like any other row.
- **Every output line ends with `\n`**, via `join('\n') + '\n'`.
- **Boundaries:** empty input → empty output file; header only → header
  plus newline; input without a trailing newline → last row still kept;
  CRLF rows keep their `\r`, so rows round-trip verbatim.

## Run

```sh
python3 main.py          # writes /output/entry.txt (the main.mjs text)
node main.mjs            # with /input/<id>.in present, writes /output/<id>.out
```

## License

MIT — see [LICENSE](LICENSE).
