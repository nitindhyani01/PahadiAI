const $ = selector => document.querySelector(selector);
const input = $('#word'), results = $('#results'), more = $('#more');
const groups = [['पानी','आग','पेड़','गाँव'],['पक्षी','हवा','बर्फ','किताब'],['दूध','मिट्टी','गाँव','पेड़']];
const icons = {
  water: 'M16 3C13 9 7 15 7 20a9 9 0 0 0 18 0C25 15 19 9 16 3Z M11 20q0 4 4 5',
  fire: 'M15 3c6 8-2 8 4 13q4-3 3-8c11 15 0 21-6 21S3 24 8 13q1 3 4 3c-2-6 4-7 3-13Z M16 29q-6-3 0-10 6 7 0 10Z',
  tree: 'M16 2 8 13h4l-7 8h5l-7 5h26l-7-5h5l-7-8h4Z M16 26v4',
  home: 'M3 16 16 5l13 11M7 13v14h18V13M13 27v-9h6v9M3 27h26',
  book: 'M16 9Q10 5 3 7v17q7-2 13 2 6-4 13-2V7Q22 5 16 9v17'
};
let saved = new Set(), page = 0, version = 0;
try { saved = new Set(JSON.parse(localStorage.getItem('pahadi.saved') || '[]')); } catch {}
function updateCount() { $('#count').textContent = saved.size; }
function notice(text) {
  const box = document.createElement('div');
  box.className = 'notice';
  box.textContent = text;
  results.append(box);
}
function addCard(word, translation) {
  const card = $('#card').content.firstElementChild.cloneNode(true);
  const kind = ({'पानी':'water','आग':'fire','पेड़':'tree','गाँव':'home'})[word] || 'book';
  const art = card.querySelector('.symbol');
  art.classList.add(kind);
  art.innerHTML = '<svg aria-hidden="true" viewBox="0 0 32 32"><path d="' + icons[kind] + '"/></svg>';
  const [hi, kum] = card.querySelectorAll('strong');
  hi.textContent = word;
  kum.textContent = translation.kumaoni;
  card.querySelector('.status').textContent = translation.review_status === 'verified' ? 'Verified' : 'Unverified translation';
  const button = card.querySelector('.save');
  const label = () => {
    button.setAttribute('aria-label', (saved.has(word) ? 'Remove from saved ' : 'Save ') + word);
    button.setAttribute('aria-pressed', saved.has(word));
  };
  label();
  button.onclick = () => {
    if (saved.has(word)) saved.delete(word); else saved.add(word);
    try { localStorage.setItem('pahadi.saved', JSON.stringify([...saved])); }
    catch { notice('Saved for this session only. Browser storage is unavailable.'); }
    updateCount();
    if (location.hash === '#saved') render();
    else label();
  };
  results.append(card);
}
async function render(query = '') {
  const current = ++version;
  const view = ['#saved','#about'].includes(location.hash) ? location.hash : '#dictionary';
  for (const link of document.querySelectorAll('nav a')) {
    if (link.hash === view) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  $('#hero').hidden = view !== '#dictionary';
  results.replaceChildren();
  more.hidden = view !== '#dictionary';
  more.textContent = query ? 'Back to explore' : 'More words ↻';
  more.onclick = () => {
    if (!query) page = (page + 1) % groups.length;
    input.value = '';
    render();
  };
  $('#title').textContent = view === '#saved' ? 'Saved words' : view === '#about' ? 'About PahadiAI' : query ? 'Search results' : 'Explore words';
  if (view === '#about') {
    notice('PahadiAI is a free Hindi to Kumaoni dictionary for people reconnecting with the language of Uttarakhand.\n\nSearch in Devanagari. A suggested spelling opens a new search. Regional usage may vary, and unverified translations still need a native speaker’s review.\n\nThe dictionary uses the Hindi–Kumaoni Parallel Corpus by swapedoc, with spacing and Unicode normalized. Saved words stay in this browser.');
    const link = document.createElement('a');
    link.href = 'https://huggingface.co/datasets/swapedoc/hindi-kumaoni-parallel-corpus';
    link.textContent = 'View dataset ↗';
    results.append(link);
    return;
  }
  const words = view === '#saved' ? [...saved] : query ? [query] : groups[page];
  if (!words.length) return notice('Your list is empty. Use the bookmark on a word to save it here.');
  notice('Looking up words…');
  try {
    const entries = await Promise.all(words.map(async word => {
      const response = await fetch('/search?q=' + encodeURIComponent(word));
      if (!response.ok) throw new Error();
      return response.json();
    }));
    if (version !== current) return;
    results.replaceChildren();
    for (const entry of entries) {
      for (const translation of entry.translations) addCard(entry.query, translation);
      if (!entry.translations.length) {
        notice(entry.suggestions.length ? 'No exact match. Did you mean…' : 'No match for “' + entry.query + '”. Try a Hindi word in Devanagari.');
        for (const option of entry.suggestions) {
          const button = document.createElement('button');
          button.textContent = option;
          button.onclick = () => search(option);
          results.append(button);
        }
      }
    }
  } catch {
    if (current !== version) return;
    results.replaceChildren();
    notice('The dictionary is unavailable. Check the local API and vocabulary.');
    const retry = document.createElement('button');
    retry.textContent = 'Try again';
    retry.onclick = () => render(query);
    results.append(retry);
  }
}
function search(word) {
  input.value = word.trim();
  if (!input.value) { render(); return input.reportValidity(); }
  render(input.value);
}
$('form').onsubmit = event => { event.preventDefault(); search(input.value); };
for (const btn of document.querySelectorAll('.tries button')) btn.onclick = () => search(btn.textContent);
input.oninput = () => { if (!input.value) render(); };
window.onhashchange = () => { input.value = ''; render(); };
updateCount();
render();
