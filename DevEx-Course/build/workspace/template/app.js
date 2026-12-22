
(() => {
  const D = JSON.parse(document.getElementById('ws-data').textContent);
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const store = {
    get(k, d) { try { const v = JSON.parse(localStorage.getItem('pe.' + k)); return v === null ? d : v; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('dv27.' + k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
  };
  let day = D.days[0];
  let L = day.lessons;
  const where = (n) => { for (const d of D.days) { const i = d.lessons.findIndex((l) => l.n === n); if (i >= 0) return [d, i]; } return null; };
  const built = new Set(D.days.map((d) => d.num));
  let li = 0, si = 0, wi = 0, di = 0, ftab = 'walk', player = null;
  let len = store.get('len', 0);               // chosen time box in minutes; 0 = use the lesson's own length
  const lenOf = () => len || L[li].minutes || 15;
  const coreOnly = () => len > 0 && len <= 10;           // 10-minute mode keeps only the core steps
  const steps = () => L[li].steps.filter((s) => !coreOnly() || s.core !== false);
  const done = new Set(store.get('done', []));
  const ran = new Set();

  /* ---------- day picker and lesson strip ---------- */
  function renderDays() {
    $('#day').innerHTML = D.dayList.map((d) => `<option value="${d.num}"${d.num === day.num ? ' selected' : ''}${built.has(d.num) ? '' : ' disabled'}>Module ${d.num} · ${esc(d.label)}${built.has(d.num) ? '' : ' (coming)'}</option>`).join('');
  }
  $('#day').addEventListener('change', (e) => { const d = D.days.find((x) => x.num === +e.target.value); if (d) go(d.lessons[0].n); });

  function renderStrip() {
    $('#strip').innerHTML = L.map((l, i) => `<button type="button" data-i="${i}"${i === li ? ' aria-current="true"' : ''} class="${done.has(l.id) ? 'done' : ''}" title="${esc(l.q)}">
      <span class="n">${String(l.n).padStart(2, '0')}</span><span><b>${esc(l.title)}</b><small>${esc(l.file)}</small></span></button>`).join('');
    const cur = $('#strip [aria-current]');
    if (cur) cur.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  $('#strip').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) setLesson(+b.dataset.i); });

  /* ---------- all lessons menu ---------- */
  function renderMenu() {
    let html = '', ph = '';
    for (const a of D.all) {
      if (a.phase !== ph) { ph = a.phase; html += `<div class="ph">${esc(ph)}</div>`; }
      const cur = a.n === L[li].n;
      html += `<button type="button" ${a.built ? `data-n="${a.n}"` : 'disabled'}${cur ? ' aria-current="true"' : ''}>${a.built ? `Lesson ${a.n} · ` : ''}${esc(a.title)}${a.built ? '' : ' <small>(coming)</small>'}</button>`;
    }
    $('#menu').innerHTML = html;
  }
  $('#allbtn').addEventListener('click', () => {
    const m = $('#menu'); m.hidden = !m.hidden; $('#allbtn').setAttribute('aria-expanded', String(!m.hidden));
    if (!m.hidden) { renderMenu(); const c = m.querySelector('[aria-current]'); if (c) c.scrollIntoView({ block: 'center' }); }
  });
  $('#menu').addEventListener('click', (e) => { const b = e.target.closest('button[data-n]'); if (b) { $('#menu').hidden = true; go(+b.dataset.n); } });
  document.addEventListener('click', (e) => { if (!e.target.closest('.all')) $('#menu').hidden = true; });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') $('#menu').hidden = true; });

  /* ---------- lesson card ---------- */
  function renderCard() {
    const l = L[li];
    $('#kick').textContent = `Module ${day.num} · ${lenOf()} minutes${coreOnly() ? ' (core steps only)' : ''} · Lesson ${l.n} of ${D.total}`;
    $('#q').textContent = l.q;
    $('#star').innerHTML = `<dt>Situation</dt><dd>${esc(l.situation)}</dd><dt class="t">Task</dt><dd class="t">${esc(l.task)}</dd>
      <dt>Action</dt><dd>${esc(l.action)}</dd><dt>Result</dt><dd>${esc(l.result)}</dd>`;
    $('#sesstag').textContent = l.sessionLabel;
    $('#ls').href = l.links.slides; $('#ll').href = l.links.lab;
    $('#prev').disabled = !where(l.n - 1); $('#next').disabled = !where(l.n + 1);
    const d = done.has(l.id);
    $('#done').classList.toggle('on', d); $('#done').setAttribute('aria-pressed', String(d));
    $('#done').textContent = d ? '✓ Completed' : 'Mark complete';
  }
  $('#prev').addEventListener('click', () => go(L[li].n - 1));
  $('#next').addEventListener('click', () => go(L[li].n + 1));
  $('#done').addEventListener('click', () => {
    const id = L[li].id; done.has(id) ? done.delete(id) : done.add(id);
    store.set('done', [...done]); renderCard(); renderStrip();
  });

  /* ---------- steps ---------- */
  function renderSteps() {
    const S = steps(); if (si >= S.length) si = 0;
    $('#stabs').innerHTML = S.map((s, i) => `<button type="button" role="tab" data-i="${i}" aria-selected="${i === si}">${i + 1} · ${esc(s.tab)}${s.core === false ? '<span class="badge opt">extra</span>' : ''}</button>`).join('');
    const s = S[si];
    if (s.quiz) { renderQuiz(s); return; }
    const cmds = s.cmds || [];
    const runnable = (c) => !c.noout;
    const allRan = cmds.filter(runnable).every((c) => ran.has(`${li}-${s.tab}-${cmds.indexOf(c)}`));
    const hasRun = cmds.some(runnable);
    const files = (s.files || []).map((f, fi) => `<details class="file"><summary>Show file · <code>${esc(f.name)}</code> · ${f.text.split('\n').length} lines</summary>
      <div class="fbar"><button type="button" class="btn" data-act="copyfile" data-f="${fi}">Copy the command that creates it</button></div><pre>${esc(f.text)}</pre></details>`).join('');
    $('#sbody').innerHTML = `<h2>${esc(s.h)}</h2>${s.p ? `<p>${esc(s.p)}</p>` : ''}${s.folder ? `<p class="runfrom">Run from: <code>${esc(s.folder)}</code></p>` : ''}${s.story ? `<p class="story">${esc(s.story)}</p>` : ''}${s.html ? `<div class="slidehtml">${s.html}</div>` : ''}
      ${s.body ? `<ul class="pts">${s.body.map((b) => `<li>${b}</li>`).join('')}</ul>` : ''}
      ${cmds.length ? `<div class="cmds">${cmds.map((c, ci) => `<div class="cmd${ran.has(`${li}-${s.tab}-${ci}`) ? ' ran' : ''}" data-c="${ci}"><code>${esc(c.c)}</code>
        <button type="button" data-act="copy" aria-label="Copy command">Copy</button>${runnable(c) ? '<button type="button" data-act="run">Run ▶</button>' : ''}</div>`).join('')}</div>` : ''}
      ${hasRun ? `<div class="row"><button type="button" class="btn pri" data-act="all">Run all ▶</button><span class="sp"></span>
        <span style="color:var(--mute);font-size:13px">Predict the output, then run. Run is a replay of captured output; to really execute these, use your own lab (Lesson 1).</span></div>` : ''}
      ${files}${(s.shots || []).map((x) => `<figure class="shot"><img src="${esc(x.src)}" alt="${esc(x.alt)}"><figcaption>${esc(x.cap || x.alt)}</figcaption></figure>`).join('')}
      ${s.note ? `<div class="notice" id="notice"${allRan || !hasRun ? '' : ' hidden'}><b>${s.noteLabel || 'What to notice.'}</b> ${esc(s.note)}</div>` : ''}${s.check ? `<div class="notice chk"><b>Checkpoint.</b> ${esc(s.check)}</div>` : ''}`;
  }
  const quizState = {};
  function renderQuiz(s) {
    const st = quizState[L[li].id] || (quizState[L[li].id] = {});
    $('#sbody').innerHTML = `<h2>${esc(s.h)}</h2><p>${esc(s.p)}</p>` + s.quiz.map((q, qi) => `<div class="quiz" data-q="${qi}"><p class="qq"><b>${qi + 1}.</b> ${esc(q.q)}</p>
      <div class="opts">${q.o.map((t, oi) => `<button type="button" class="btn opt${st[qi] === undefined ? '' : oi === q.a ? ' right' : oi === st[qi] ? ' wrong' : ''}" data-qo="${oi}"${st[qi] === undefined ? '' : ' disabled'}>${'abc'[oi]}) ${esc(t)}</button>`).join('')}</div>
      <p class="why"${st[qi] === undefined ? ' hidden' : ''}>${st[qi] === q.a ? '✓ ' : 'Not quite. '}${esc(q.why)}</p></div>`).join('');
  }
  $('#stabs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { si = +b.dataset.i; renderSteps(); } });
  $('#sbody').addEventListener('click', async (e) => {
    const qb = e.target.closest('button[data-qo]');
    if (qb) { const s0 = steps()[si]; const qi = +qb.closest('.quiz').dataset.q; (quizState[L[li].id] || (quizState[L[li].id] = {}))[qi] = +qb.dataset.qo; renderQuiz(s0); return; }
    const b = e.target.closest('button[data-act]'); if (!b) return;
    const s = steps()[si];
    if (b.dataset.act === 'copyfile') {
      const f = s.files[+b.dataset.f];
      try { await navigator.clipboard.writeText(f.src || `${f.name.includes('/') ? `mkdir -p ${f.name.replace(/\/[^/]*$/, '')} && ` : ''}cat > ${f.name} <<'EOF'\n${f.text}\nEOF`); b.textContent = 'Copied'; } catch (err) { b.textContent = 'Select it'; }
      setTimeout(() => { b.textContent = 'Copy the command that creates it'; }, 1400);
      return;
    }
    if (b.dataset.act === 'copy') {
      const cc = s.cmds[+b.closest('.cmd').dataset.c]; const c = cc.full || cc.c;
      try { await navigator.clipboard.writeText(c); b.textContent = 'Copied'; } catch (err) { b.textContent = 'Select it'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 1400);
      return;
    }
    const list = b.dataset.act === 'all' ? s.cmds.map((_, i) => i).filter((i) => !s.cmds[i].noout) : [+b.closest('.cmd').dataset.c];
    const key = `${li}-${s.tab}`;
    for (const ci of list) {
      run(s.cmds[ci].c, s.cmds[ci].out, () => {
        ran.add(`${key}-${ci}`);
        if (`${li}-${steps()[si].tab}` === key) {
          const row = $(`#sbody .cmd[data-c="${ci}"]`); if (row) row.classList.add('ran');
          if (s.cmds.every((c, k) => c.noout || ran.has(`${key}-${k}`))) { const n = $('#notice'); if (n) n.hidden = false; }
        }
      });
    }
  });

  /* ---------- recorded terminal ---------- */
  const screen = $('#screen');
  let token = 0, chain = Promise.resolve(), fast = store.get('fast', false);
  const hint = () => '<div class="hint">Press Run on a command, or Run all. Every output here was captured from a real run on the course lab: a kind cluster named fastbite-platform, Kubernetes v1.37. Your own machine shows its own names, ages and IP addresses.</div>';
  function termClear() { token++; chain = Promise.resolve(); screen.innerHTML = hint(); $('#tstatus').textContent = 'Ready'; }
  function scroll() { screen.scrollTop = screen.scrollHeight; }
  function run(cmd, out, after) {
    const tok = token;
    chain = chain.then(async () => {
      if (tok !== token) return;
      const h = screen.querySelector('.hint'); if (h) h.remove();
      $('#tstatus').textContent = 'Running…';
      const line = document.createElement('div');
      line.innerHTML = '<span class="p">$ </span><span class="c"></span><span class="caret">&nbsp;</span>';
      screen.append(line); scroll();
      const c = line.querySelector('.c');
      if (fast || reduce) c.textContent = cmd;
      else { const dl = Math.max(1, Math.min(16, Math.floor(3000 / cmd.length))); for (const ch of cmd) { if (tok !== token) return; c.textContent += ch; await sleep(dl); } await sleep(200); }
      if (tok !== token) return;
      line.querySelector('.caret').remove();
      if (out) { const o = document.createElement('div'); o.className = 'o'; o.textContent = out; screen.append(o); }
      scroll();
      await sleep(fast || reduce ? 50 : 260);
      $('#tstatus').textContent = 'Captured output · kind-fastbite-platform';
      if (after) after();
    });
    return chain;
  }
  $('#tclear').addEventListener('click', termClear);
  function speedLabel() { $('#tspeed').textContent = fast ? 'Speed: instant' : 'Speed: typing'; }
  $('#tspeed').addEventListener('click', () => { fast = !fast; store.set('fast', fast); speedLabel(); });
  speedLabel();

  /* ---------- walkthrough and diagrams ---------- */
  function wrap(s, max) {
    const out = []; let cur = '';
    for (const w of s.split(' ')) { if ((cur + ' ' + w).trim().length > max && cur) { out.push(cur); cur = w; } else cur = (cur + ' ' + w).trim(); }
    if (cur) out.push(cur);
    return out.slice(0, 2);
  }
  function flowSvg(f) {
    // One row for up to 4 steps; otherwise two rows that snake: left to right, down, right to left.
    // On a phone: two columns, snaking down.
    const n = f.nodes.length, narrow = isNarrow();
    const cols = narrow ? Math.min(n, 2) : n <= 4 ? n : Math.ceil(n / 2), rows = Math.ceil(n / cols);
    const W = narrow ? 360 : 640, gap = 34, vgap = 36, bw = (W - gap * (cols - 1)) / cols, bh = 92, pad = 4;
    const max = Math.max(10, Math.floor(bw / 7.4));
    const pos = (i) => { const r = Math.floor(i / cols), c = i % cols; return { x: (r % 2 ? cols - 1 - c : c) * (bw + gap), y: pad + r * (bh + vgap), r }; };
    const H = pad * 2 + rows * bh + (rows - 1) * vgap;
    const arrow = (i, x1, y1, x2, y2) => {
      const dx = Math.sign(x2 - x1), dy = Math.sign(y2 - y1), ex = x2 - dx * 9, ey = y2 - dy * 9;
      const head = dy ? `M${x2 - 6},${ey} L${x2},${y2} L${x2 + 6},${ey} z` : `M${ex},${y2 - 6} L${x2},${y2} L${ex},${y2 + 6} z`;
      return `<line data-e="${i}" x1="${x1}" y1="${y1}" x2="${ex}" y2="${ey}"/><path data-e="${i}" class="ah" d="${head}"/>`;
    };
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(f.nodes.map((x) => x[0]).join(', then '))}">`;
    f.nodes.forEach((nd, i) => {
      const { x, y } = pos(i);
      const sub = wrap(nd[1], max).map((t, k) => `<text class="s" x="${x + bw / 2}" y="${y + 60 + k * 16}" text-anchor="middle">${esc(t)}</text>`).join('');
      s += `<g class="nd" data-i="${i}" tabindex="0" role="button" aria-label="Step ${i + 1}: ${esc(nd[0])}"><rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="12"/>
        <text x="${x + bw / 2}" y="${y + 34}" text-anchor="middle" font-weight="700">${esc(nd[0])}</text>${sub}</g>`;
      if (i < n - 1) {
        const a = pos(i), b = pos(i + 1), cy = a.y + bh / 2;
        if (a.r !== b.r) s += arrow(i, a.x + bw / 2, a.y + bh + 4, a.x + bw / 2, b.y - 4);
        else if (b.x > a.x) s += arrow(i, a.x + bw + 4, cy, b.x - 4, cy);
        else s += arrow(i, a.x - 4, cy, b.x + bw + 4, cy);
      }
    });
    return s + '</svg>';
  }
  const isNarrow = () => innerWidth < 600;
  let wasNarrow = isNarrow();
  addEventListener('resize', () => { if (isNarrow() !== wasNarrow) { wasNarrow = isNarrow(); if (ftab === 'walk') { stopPlay(); renderFlow(); } } });
  function walkState() {
    const f = L[li].flow, st = f.steps[wi];
    document.querySelectorAll('#fbody .nd').forEach((g) => {
      const i = +g.dataset.i, reached = f.steps.slice(0, wi + 1).some((x) => x[0] === i);
      g.classList.toggle('on', i === st[0]); g.classList.toggle('seen', reached && i !== st[0]);
    });
    document.querySelectorAll('#fbody [data-e]').forEach((e) => e.classList.toggle('seen', +e.dataset.e < st[0]));
    $('#wcount').textContent = `${wi + 1} / ${f.steps.length}`;
    $('#wtext').innerHTML = `<b>${esc(f.nodes[st[0]][0])}.</b> ${esc(st[1])}`;
    $('#wprev').disabled = wi === 0; $('#wnext').disabled = wi === f.steps.length - 1;
  }
  function stopPlay() { if (player) { clearInterval(player); player = null; } const p = $('#wplay'); if (p) p.textContent = 'Play walkthrough ▶'; }
  function renderFlow() {
    const l = L[li];
    const nd = l.diagrams.length;
    $('#ftabs').innerHTML = `<button type="button" role="tab" data-t="walk" aria-selected="${ftab === 'walk'}">Walkthrough</button>` +
      (nd ? `<button type="button" role="tab" data-t="dia" aria-selected="${ftab === 'dia'}">Diagrams (${nd})</button>` : '') +
      (l.faq ? `<button type="button" role="tab" data-t="faq" aria-selected="${ftab === 'faq'}">Pitfalls &amp; FAQ</button>` : '');
    if (ftab === 'faq' && l.faq) {
      const f = l.faq;
      $('#fbody').innerHTML = `<div class="faq">${f.pitfalls && f.pitfalls.length ? `<h3>Watch out for</h3><ul>${f.pitfalls.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
        ${f.qa && f.qa.length ? `<h3>Questions you will hear</h3>${f.qa.map((x) => `<details><summary>${esc(x[0])}</summary><p>${esc(x[1])}</p></details>`).join('')}` : ''}
        ${f.limits && f.limits.length ? `<h3>Honest limits</h3><ul>${f.limits.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}</div>`;
      return;
    }
    if (ftab === 'dia' && nd) {
      const d = l.diagrams[di];
      $('#fbody').innerHTML = `<div class="flow"><figure class="dia">${d.svg}</figure></div>
        <div class="dnav"><button type="button" class="btn" id="dprev"${di === 0 ? ' disabled' : ''}>←</button><span class="count">${di + 1} / ${nd}</span>
        <button type="button" class="btn" id="dnext"${di === nd - 1 ? ' disabled' : ''}>→</button><span style="color:var(--mute)">${esc(d.caption)}</span></div>`;
      $('#dprev').onclick = () => { di--; renderFlow(); };
      $('#dnext').onclick = () => { di++; renderFlow(); };
      return;
    }
    $('#fbody').innerHTML = `<div class="flow">${flowSvg(l.flow)}</div>
      <div class="wctl"><button type="button" class="btn" id="wprev" aria-label="Previous step">←</button><span class="count" id="wcount"></span>
      <button type="button" class="btn" id="wnext" aria-label="Next step">→</button><span class="sp" style="flex:1"></span>
      <button type="button" class="btn acc" id="wplay">Play walkthrough ▶</button></div><div class="wtext" id="wtext" aria-live="polite"></div>`;
    $('#wprev').onclick = () => { stopPlay(); wi--; walkState(); };
    $('#wnext').onclick = () => { stopPlay(); wi++; walkState(); };
    $('#wplay').onclick = () => {
      if (player) { stopPlay(); return; }
      if (wi === l.flow.steps.length - 1) { wi = 0; walkState(); }
      $('#wplay').textContent = 'Pause ❚❚';
      player = setInterval(() => { if (wi >= l.flow.steps.length - 1) { stopPlay(); return; } wi++; walkState(); }, 3800);
    };
    document.querySelectorAll('#fbody .nd').forEach((g) => {
      const go = () => { const k = l.flow.steps.findIndex((x) => x[0] === +g.dataset.i); if (k >= 0) { stopPlay(); wi = k; walkState(); } };
      g.addEventListener('click', go);
      g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
    });
    walkState();
  }
  $('#ftabs').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { stopPlay(); ftab = b.dataset.t; renderFlow(); } });

  /* ---------- 20-minute lesson timer ---------- */
  let left = 15 * 60, tick = null;
  function showTime() {
    const a = Math.abs(left), t = `${left < 0 ? '+' : ''}${String(Math.floor(a / 60)).padStart(2, '0')}:${String(a % 60).padStart(2, '0')}`;
    $('#tm').textContent = t; $('#timer').classList.toggle('over', left < 0);
  }
  $('#tstart').addEventListener('click', () => {
    if (tick) { clearInterval(tick); tick = null; $('#tstart').textContent = '▶'; $('#tstart').setAttribute('aria-label', 'Start the lesson timer'); return; }
    tick = setInterval(() => { left--; showTime(); }, 1000);
    $('#tstart').textContent = '❚❚'; $('#tstart').setAttribute('aria-label', 'Pause the timer');
  });
  function resetTimer() { if (tick) { clearInterval(tick); tick = null; $('#tstart').textContent = '▶'; } left = lenOf() * 60; showTime(); }
  $('#treset').addEventListener('click', resetTimer);
  $('#tlen').addEventListener('change', (e) => { len = +e.target.value; store.set('len', len); si = 0; renderCard(); renderSteps(); resetTimer(); });
  function syncLen() { $('#tlen').value = String(len); }

  /* ---------- navigation ---------- */
  function setLesson(i, keep) {
    if (i < 0 || i >= L.length) return;
    li = i;
    if (!keep) { si = 0; wi = 0; di = 0; ftab = 'walk'; }
    stopPlay(); termClear();
    renderDays(); renderStrip(); renderCard(); renderSteps(); renderFlow(); syncLen(); resetTimer();
    store.set('n', L[li].n);
    history.replaceState(null, '', '#lesson-' + L[li].n);
  }
  // go to a lesson by its course-wide number, switching day if needed
  function go(n) {
    const w = where(n); if (!w) return false;
    day = w[0]; L = day.lessons; setLesson(w[1]); return true;
  }
  const m = location.hash.match(/^#lesson-(\d+)$/);
  if (!(m && go(+m[1])) && !go(store.get('n', 1))) go(D.days[0].lessons[0].n);
  addEventListener('hashchange', () => {
    const k = location.hash.match(/^#lesson-(\d+)$/);
    if (k && +k[1] !== L[li].n) go(+k[1]);
  });
})();

