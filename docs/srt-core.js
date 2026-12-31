'use strict';

// Keep the intersection with [startMs, endMs) in source order, including overlaps.
function trimSrt(text, startMs, endMs) {
  if (!Number.isSafeInteger(startMs) || !Number.isSafeInteger(endMs) || startMs < 0 || endMs <= startMs) {
    throw new Error('Use whole milliseconds with 0 ≤ start < end.');
  }
  if (typeof text !== 'string') throw new Error('Block 1 needs SRT text.');
  if (text.length > 1048576 || new TextEncoder().encode(text).length > 1048576) {
    throw new Error('Use an SRT file of at most 1 MiB.');
  }

  function parse(value) {
    const parts = /^(\d{2}):([0-5]\d):([0-5]\d),(\d{3})$/.exec(value.trim());
    if (!parts) throw new Error('Block ' + total + ' needs HH:MM:SS,mmm timestamps.');
    const [, h, m, s, ms] = parts.map(Number);
    return ((h * 60 + m) * 60 + s) * 1000 + ms;
  }

  function format(value) {
    const two = n => String(Math.floor(n)).padStart(2, '0');
    return two(value / 3600000) + ':' + two(value / 60000 % 60) + ':' +
      two(value / 1000 % 60) + ',' + String(value % 1000).padStart(3, '0');
  }

  const lines = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n').split('\n');
  const output = [];
  let total = 0;
  for (let i = 0; i < lines.length;) {
    if (!lines[i].trim()) {
      i++;
      continue;
    }
    const block = 'Block ' + (++total);
    if (total > 10000) throw new Error(block + ' exceeds the 10,000 cue limit.');
    if (!/^\d+$/.test(lines[i++].trim())) throw new Error(block + ' needs a cue number.');
    const times = (lines[i++] || '').split('-->');
    if (times.length !== 2) throw new Error(block + ' needs a start --> end line.');
    const from = parse(times[0]);
    const to = parse(times[1]);
    if (to <= from) throw new Error(block + ' must end after it starts.');

    const first = i;
    while (i < lines.length && lines[i].trim()) {
      if (/^\d{2}:\d{2}:\d{2},\d{3}\s*-->/.test(lines[i].trim())) {
        throw new Error(block + ' needs a blank line before the next cue.');
      }
      i++;
    }
    if (first === i) throw new Error(block + ' needs caption text.');
    if (to <= startMs || from >= endMs) continue;
    const start = format(Math.max(from, startMs) - startMs);
    const end = format(Math.min(to, endMs) - startMs);
    output.push([output.length + 1, start + ' --> ' + end, ...lines.slice(first, i)].join('\n') + '\n\n');
  }
  if (!total) throw new Error('Block 1 is missing. Provide at least one SRT cue.');
  return { srt: output.join(''), kept: output.length, total };
}

if (typeof module !== 'undefined') module.exports = { trimSrt };
