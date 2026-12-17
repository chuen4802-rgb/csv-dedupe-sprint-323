#!/usr/bin/env python3
"""Entry generator: writes the Node CSV-dedupe program to /output/entry.txt.

Design trade-offs for the embedded main.mjs program:
- Whole-row comparison, no CSV field parsing: the spec dedupes identical
  rows, so parsing fields would only add work per row.
- One synchronous read + one split + one pass + one join/write: the fewest
  passes over a large input, and no per-line async/stream overhead.
- A Set holds every row already emitted. Comparing Set size before/after
  add() costs one hash lookup per row instead of has()+add()'s two.
  The header is simply the first
  row through the loop, so it seeds the Set and any later data row that
  exactly repeats the header is dropped -- header prints exactly once.
- Trailing empty line(s) at end of input are popped (a final newline's
  artifact, or an explicit blank last line); a blank row in the middle
  survives and is deduped like any other row.
- Splitting on "\\n" keeps a "\\r" from CRLF input attached to its row, so
  rows round-trip verbatim.
"""

import os

PROGRAM = """import {readFileSync,writeFileSync,readdirSync,mkdirSync} from 'node:fs';
// Find the single judge input; its stem names the output file.
const file=readdirSync('/input').find(f=>f.endsWith('.in'));
const lines=readFileSync('/input/'+file,'utf8').split('\\n');
while(lines.at(-1)==='')lines.pop(); // ignore trailing empty line(s)
const seen=new Set(),out=[];
for(const line of lines){
  const n=seen.size;
  seen.add(line); // header seeds the Set, so its repeats drop too
  if(seen.size!==n)out.push(line); // first occurrence, original order
}
mkdirSync('/output',{recursive:true});
writeFileSync('/output/'+file.slice(0,-3)+'.out',
  out.length?out.join('\\n')+'\\n':'');
"""


def main() -> None:
    text = PROGRAM if PROGRAM.endswith("\n") else PROGRAM + "\n"
    # Exactly one trailing newline, 1-1000 chars, non-blank.
    assert text.strip(), "program must be non-blank"
    assert 1 <= len(text) <= 1000, f"program is {len(text)} chars, limit 1000"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
