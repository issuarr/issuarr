/* Tools > Library check: damaged and wrapped comics, and what to do with each. */
(function () {
  'use strict';

  var st = { data: null, poll: null, sel: {}, lastPick: null, jobSeen: false };

  // Which files each bulk action applies to, and how the rest are described when they're left.
  var BULK = {
    redownload: { fits: function (f) { return f.issueid && !f.repack; }, ask: 'Move {n} to the trash and mark their issues Wanted, so they\'re searched for again?',
                  ok: 'Download again', left: ['isn\'t matched to an issue or is a solid RAR', 'aren\'t matched to an issue or are solid RARs'] },
    remove: { fits: function () { return true; }, ask: 'Move {n} to the trash?', ok: 'Remove', left: ['', ''] },
    unwrap: { fits: function (f) { return f.unwrap; }, ask: 'Unwrap {n}? Each original goes to the trash.', ok: 'Unwrap', left: ['has nothing to unwrap', 'have nothing to unwrap'] },
    repack: { fits: function (f) { return f.repack; }, ask: 'Repack {n} as .cbz? The originals go to the trash.', ok: 'Repack', left: ['isn\'t a solid RAR', 'aren\'t solid RARs'] }
  };

  function $(id) { return document.getElementById(id); }
  function toast(msg, ok) { if (window.Issuarr) window.Issuarr.toast(msg, ok); }
  function esc(t) {
    return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function files(n) { return n === 1 ? '1 file' : n + ' files'; }
  function post(url, params) {
    return fetch(url, { method: 'POST', credentials: 'same-origin',
                        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                        body: new URLSearchParams(params || {}).toString() })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
  }
  function jobRunning(d) { return !!(d && d.job && d.job.state === 'running'); }
  function picked() { return st.data ? st.data.files.filter(function (f) { return st.sel[f.path]; }) : []; }

  function load() {
    clearTimeout(st.poll);
    fetch('library_check_status', { credentials: 'same-origin', cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        st.data = d;
        if (jobRunning(d)) st.jobSeen = true;
        else if (st.jobSeen && d.job) {
          st.jobSeen = false;
          st.sel = {};
          toast(d.job.note, !d.job.failed);
        }
        var listed = {};
        d.files.forEach(function (f) { listed[f.path] = true; });
        Object.keys(st.sel).forEach(function (p) { if (!listed[p]) delete st.sel[p]; });
        render();
        if (d.state === 'running') st.poll = setTimeout(load, 3000);
        else if (jobRunning(d)) st.poll = setTimeout(load, 2000);
      })
      .catch(function () { $('lc-note').textContent = 'Couldn\'t get the results. Check the log.'; });
  }

  function row(f, n, job) {
    var where = f.series ? '<a href="comicDetails?ComicID=' + encodeURIComponent(f.comicid) + '">' + esc(f.series) + (f.year ? ' (' + esc(f.year) + ')' : '') + '</a>' + (f.number ? ' #' + esc(f.number) : '') : '';
    var fix = f.unwrap || f.repack;
    var off = job ? ' disabled' : '';
    var acts = (f.unwrap ? '<button type="button" class="btn btn-sm btn-primary" data-act="unwrap" data-n="' + n + '"' + off + '>Unwrap</button>' : '') +
      (f.repack ? '<button type="button" class="btn btn-sm btn-primary" data-act="repack" data-n="' + n + '" title="Make it a .cbz with the same pages; the original goes to the trash"' + off + '>Repack to .cbz</button>' : '') +
      (f.issueid && !f.repack ? '<button type="button" class="btn btn-sm' + (fix ? '' : ' btn-primary') + '" data-act="redownload" data-n="' + n + '" title="Move it to the trash and mark the issue Wanted"' + off + '>Download again</button>' : '') +
      '<button type="button" class="btn btn-sm btn-ghost" data-act="remove" data-n="' + n + '" title="Move it to the trash"' + off + '>Remove</button>';
    var label = { nested: ['is-snatched', 'Wrapped'], repack: ['is-snatched', 'Solid RAR'] }[f.status] || ['is-failed', 'Damaged'];
    var on = !!st.sel[f.path];
    return '<li class="lc-file' + (on ? ' is-picked' : '') + '"><input type="checkbox" data-pick="' + n + '" aria-label="Select ' + esc(f.name) + '"' +
      (on ? ' checked' : '') + off + '><div class="lc-main"><span class="status ' + label[0] + '">' + label[1] + '</span> <span class="mono">' + esc(f.name) + '</span>' +
      '<small class="muted">' + (where ? where + ' · ' : '') + esc(f.detail) + '</small></div>' +
      '<div class="lc-acts">' + acts + '</div></li>';
  }

  function render() {
    var d = st.data, running = d.state === 'running', job = jobRunning(d), busy = running || job;
    $('lc-scan').disabled = busy;
    $('lc-stop').hidden = !busy;
    var note;
    if (job) note = 'Working on file ' + d.job.done + ' of ' + d.job.total + '…';
    else if (running) note = 'Checking file ' + d.done + ' of ' + (d.total || '…') + ' (' + d.opened + ' opened, ' + d.trusted + ' already read through by WebP, the rest unchanged since last time).';
    else if (d.error) note = 'The check stopped after ' + d.done + ' of ' + d.total + ' files: ' + d.error + '. Files after that weren\'t checked; see the log.';
    else if (!d.checked) note = 'Not checked yet.';
    else note = d.files.length ? d.files.length + (d.files.length === 1 ? ' file needs' : ' files need') + ' a look.' : 'Every file checked out.';
    if (!busy && d.finished) note += ' Last run ' + d.finished + '.';
    if (d.unchecked) note += ' ' + d.unchecked + ' ' + (d.unchecked === 1 ? 'file' : 'files') + ' couldn\'t be checked (a .cbr needs unrar installed; the log names any others).';
    $('lc-note').textContent = note;
    $('lc-list').innerHTML = d.files.map(function (f, n) { return row(f, n, job); }).join('');
    renderBulk(busy, job);
  }

  function renderBulk(busy, job) {
    var d = st.data, sel = picked();
    $('lc-all-wrap').hidden = !d.files.length;
    $('lc-all').checked = d.files.length > 0 && sel.length === d.files.length;
    $('lc-all').indeterminate = sel.length > 0 && sel.length < d.files.length;
    $('lc-all').disabled = !!job;
    $('lc-bulk').hidden = !sel.length;
    $('lc-bulk-count').textContent = files(sel.length) + ' selected';
    $('lc-bulk').querySelectorAll('[data-bulk]').forEach(function (b) {
      b.disabled = !!busy || !sel.some(BULK[b.getAttribute('data-bulk')].fits);
    });
    $('lc-bulk-none').disabled = !!job;
  }

  function bulk(action) {
    var how = BULK[action], sel = picked();
    var fit = sel.filter(how.fits).length, left = sel.length - fit;
    if (!fit) return;
    var msg = how.ask.replace('{n}', files(fit)) + (left ? ' ' + (left === 1 ? '1 ticked file ' + how.left[0] : left + ' ticked files ' + how.left[1]) + ' and will be left as ' + (left === 1 ? 'it is.' : 'they are.') : '');
    window.Issuarr.ask(msg, { ok: how.ok, danger: action === 'remove' || action === 'redownload' }, function () {
      post('library_check_act_many', { action: action, paths: JSON.stringify(sel.map(function (f) { return f.path; })) })
        .then(function (r) {
          if (!r.ok) { toast(r.note, false); return; }
          st.jobSeen = true;
          load();
        })
        .catch(function () { toast('That didn\'t work. Check the log.', false); load(); });
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    // Shift-click a checkbox: everything between it and the last one clicked follows it.
    var pk = t.closest && t.closest('#lc-list [data-pick]');
    if (pk) {
      var n = +pk.getAttribute('data-pick'), list = st.data.files;
      var from = e.shiftKey && st.lastPick !== null && st.lastPick < list.length ? st.lastPick : n;
      list.slice(Math.min(from, n), Math.max(from, n) + 1).forEach(function (f) { if (pk.checked) st.sel[f.path] = true; else delete st.sel[f.path]; });
      st.lastPick = n;
      render();
      var again = document.querySelector('#lc-list [data-pick="' + n + '"]');
      if (again) again.focus();
      return;
    }
    var bb = t.closest && t.closest('#lc-bulk [data-bulk]');
    if (bb) { bulk(bb.getAttribute('data-bulk')); return; }
    var b = t.closest && t.closest('[data-act]');
    if (!b) return;
    var f = st.data.files[+b.getAttribute('data-n')], act = b.getAttribute('data-act');
    var ask = { remove: 'Move ' + f.name + ' to the trash?', redownload: 'Move ' + f.name + ' to the trash and search for the issue again?' }[act];
    if (ask && !confirm(ask)) return;
    b.closest('.lc-file').querySelectorAll('button').forEach(function (x) { x.disabled = true; });
    post('library_check_act', { path: f.path, action: act })
      .then(function (r) { toast(r.note, !!r.ok); load(); })
      .catch(function () { toast('That didn\'t work. Check the log.', false); load(); });
  });

  $('lc-all').addEventListener('change', function (e) {
    st.sel = {};
    if (e.target.checked) st.data.files.forEach(function (f) { st.sel[f.path] = true; });
    st.lastPick = null;
    render();
  });
  $('lc-bulk-none').addEventListener('click', function () { st.sel = {}; st.lastPick = null; render(); });
  $('lc-scan').addEventListener('click', function () {
    if (!st.data.checked && !confirm('The first check reads every comic file that WebP hasn\'t already read through, from start to finish. On a large library this can take hours. Run it now?')) return;
    post('library_check_scan').then(load).catch(function () { toast('Couldn\'t start. Check the log.', false); });
  });
  $('lc-stop').addEventListener('click', function () { post('library_check_stop'); });

  load();
})();
