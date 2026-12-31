'use strict';

const assert = require('node:assert/strict');
const { trimSrt } = require('../docs/srt-core.js');

const source = [
  '1\n00:00:00,000 --> 00:00:01,500\nBefore',
  ' 8 \n 00:00:01,000  -->  00:00:03,050 \n<i>First</i>\n  Line two',
  '9\n00:00:03,000 --> 00:00:07,000\nLast 世界',
  '10\n00:00:06,000 --> 00:00:06,001\nAfter',
].join('\n \n');
assert.deepEqual(trimSrt('\uFEFF\n' + source.replaceAll('\n', '\r\n'), 1500, 6000), {
  srt: '1\n00:00:00,000 --> 00:00:01,550\n<i>First</i>\n  Line two\n\n' +
       '2\n00:00:01,500 --> 00:00:04,500\nLast 世界\n\n',
  kept: 2, total: 4,
});
assert.deepEqual(trimSrt(source, 7000, 8000), { srt: '', kept: 0, total: 4 });
const header = '1\n00:59:59,999 --> 01:00:00,001\n';
const cue = header + 'A\n\n';
assert.equal(trimSrt(cue, 0, 3600001).srt, cue);
assert.equal(trimSrt(cue, 3600000, 3600001).srt, '1\n00:00:00,000 --> 00:00:00,001\nA\n\n');

for (const args of [[-1, 1], [1, 1], [3, 2], [0.1, 1], [0, '1'], [0, Infinity]]) {
  assert.throws(() => trimSrt(cue, ...args), /millisecond/);
}
for (const input of [null, '', ' \n\t', '\uFEFF\r\n']) {
  assert.throws(() => trimSrt(input, 0, 1), /Block 1/);
}
for (const broken of [
  header + '  ', 'not numeric\n' + header, header.replace(',', '.') + 'X',
  header.replace('59:', '60:') + 'X', header.replace('-->', '->') + 'X',
  header.replace('01:00:00,001', '00:59:59,999') + 'X', cue.trim() + '\n' + cue,
]) {
  assert.throws(() => trimSrt(cue + broken, 0, 1), /Block 2/);
}
const html = '  <script>literal text</script>  ';
assert.equal(trimSrt('3\n00:00:00,000 --> 00:00:07,000\n' + html, 1500, 6000).srt,
  '1\n00:00:00,000 --> 00:00:04,500\n' + html + '\n\n');
assert.throws(() => trimSrt(cue + '2\nPrivate --> 00:00:02,000\nCaption', 0, 1),
  err => err instanceof Error && err.message.includes('Block 2') && !/Private|Caption/.test(err.message));
const full = header + 'é'.repeat((1024 * 1024 - header.length) / 2);
assert.equal(trimSrt(full, 0, 1).total, 1);
assert.throws(() => trimSrt(full + 'é', 0, 1), /1 MiB/);
assert.equal(trimSrt(cue.repeat(10000), 0, 1).total, 10000);
assert.throws(() => trimSrt(cue.repeat(10001), 0, 1), /Block 10001/);
console.log('SRT trim checks passed.');
