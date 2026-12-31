'use strict';

const byId = id => document.getElementById(id);
const source = byId('source');
const output = byId('output');
const result = byId('result');
const download = byId('download');
const file = byId('file');

function milliseconds(value) {
  const parts = /^(?:(\d{1,2}):([0-5]\d):([0-5]\d)|(\d{1,6}))(?:[.,](\d{1,3}))?$/.exec(value.trim());
  if (!parts) throw new Error('Enter a time like 00:00:12.500 or 12.5 seconds.');
  const seconds = parts[4] ?? Number(parts[1]) * 3600 + Number(parts[2]) * 60 + Number(parts[3]);
  return seconds * 1000 + Number((parts[5] || '').padEnd(3, '0'));
}

function fail(message) {
  result.textContent = message;
  result.classList.add('problem');
  output.value = '';
  download.disabled = true;
}

function update() {
  byId('length').textContent = '—';
  try {
    const start = milliseconds(byId('start').value);
    const end = milliseconds(byId('finish').value);
    if (end <= start) return fail('Choose an end time after the start.');
    byId('length').textContent = ((end - start) / 1000).toFixed(3) + ' s';
    if (!source.value.trim()) return fail('Open an SRT file or paste captions to begin.');
    const {srt, kept, total} = trimSrt(source.value, start, end);
    if (!kept) return fail('No captions overlap this clip. Try a different time range.');
    output.value = srt;
    download.disabled = false;
    result.classList.remove('problem');
    result.textContent = 'Kept ' + kept + ' of ' + total + ' captions. Ready to download.';
  } catch (error) {
    fail(error.message);
  }
}

let request = 0;
byId('open').onclick = () => file.click();
file.onchange = async () => {
  const selected = file.files[0];
  if (!selected) return;
  file.value = '';
  const id = ++request;
  if (selected.size > 1048576) return fail('Choose an SRT file of at most 1 MiB.');
  try {
    const data = await selected.arrayBuffer();
    if (id !== request) return;
    source.value = new TextDecoder('utf-8', {fatal:true}).decode(data);
    update();
  } catch {
    fail('Could not open this file. Choose a UTF-8 SRT.');
  }
};
byId('sample').onclick = () => {
  request++;
  for (const field of [source, byId('start'), byId('finish')]) field.value = field.defaultValue;
  update();
};
download.onclick = () => {
  const url = URL.createObjectURL(new Blob([output.value], {type:'text/plain;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'trimmed.srt';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
};
source.oninput = () => { request++; update(); };
byId('start').oninput = byId('finish').oninput = update;
update();
