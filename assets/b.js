(() => {
  'use strict';

  const plural = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
  const money = cents => '$' + (cents / 100).toFixed(2);

  function init(id, setup) {
    const root = document.getElementById(id);
    const box = root && root.querySelector('.b-app');
    if (!box || box.dataset.bReady) return;
    const el = name => box.querySelector('[data-b="' + name + '"]');
    const set = (name, text) => { el(name).textContent = text; };
    const cell = (name, value, note) => { set(name, value); set(name + '-note', note); };
    const slider = (name, unit) => {
      const value = Number(el(name).value);
      set(name + '-text', value + unit);
      el(name).setAttribute('aria-valuetext', value + unit);
      return value;
    };
    const render = setup({box, el, set, cell, slider});
    const reset = () => {
      for (const input of box.querySelectorAll('input')) input.value = input.defaultValue;
      for (const select of box.querySelectorAll('select')) select.selectedIndex = 0;
      render(true);
    };
    box.querySelector('[data-b-reset]').addEventListener('click', reset);
    box.addEventListener('input', () => render(false));
    box.addEventListener('change', () => render(false));
    reset();
    box.dataset.bReady = '1';
    box.hidden = false;
  }

  function start() {
    init('w4-evidence', ({el, cell, slider, set}) => () => {
      const day = slider('day', '');
      const source = el('source').value;
      const linked = source !== 'plain';
      const firstComplete = !linked || source === 'found';
      const windowDays = linked ? 7 : 30;
      const verdict = day <= windowDays ? 'Eligible' : 'Decline';
      const rule = '1 search. The ' + windowDays + '-day limit applies.';
      cell('fixed', firstComplete ? verdict : 'Refer',
        firstComplete ? rule : '1 search. The linked rule is missing.');
      const unavailable = source === 'lost';
      cell('adaptive', unavailable ? 'Refer' : verdict, firstComplete ? rule :
        unavailable ? '2 searches. The reference is still missing.' :
          '2 searches. The second found the 7-day limit.');
      const change = day > 7 && day <= 30;
      set('reason', unavailable ? 'Another search added no evidence. Both desks still need human help.' :
        firstComplete ? 'The first search settles the case. A follow-up would add no required evidence.' :
        change ? 'The 7-day exception reverses the answer suggested by the base policy.' :
          'The base policy gives the same answer by luck. Only the second search verifies the exception.');
    });

    init('w4-price', ({el, slider, cell, set}) => {
      el('threshold').addEventListener('click', () => {
        el('price').value = String(Number(el('wins').value) * 30 / 5);
        draw();
      });
      function draw() {
      const wins = slider('wins', '');
      const price = slider('price', '¢');
      const spend = price * 5;
      const avoided = wins * 30;
      const balance = avoided - spend;
      cell('fixed', '6 of 10', money(price * 10) + ' for 10 lookups');
      cell('adaptive', (6 + wins) + ' of 10', money(price * 15) + ' for 15 lookups');
      cell('increment', wins ? Number((spend / wins).toFixed(2)) + '¢' : 'Undefined',
        spend + '¢ extra spend ÷ ' + plural(wins, 'gain'));
      set('reason', 'Avoided referrals save ' + avoided + '¢. ' +
        (balance > 0 ? 'Net savings of ' + balance + '¢.' : balance < 0 ?
          'The desk spends ' + (-balance) + '¢ more overall.' :
          'The desk breaks even at ' + price + '¢ per lookup across five extra searches.'));
      }
      return draw;
    });

    init('w5-intent', ({el, cell, set}) => {
      let paper, store, withdrawn, stale, story;
      function draw(reset) {
        if (reset) {
          paper = store = withdrawn = false;
          stale = 0;
          story = 'The active request and queued draft agree. What should survive a route change?';
        }
        const route = store ? 'Store return' : 'Pickup';
        const extra = paper ? 'Paper receipt' : 'No paper receipt requested';
        el('add').disabled = paper || withdrawn;
        el('revise').disabled = store || withdrawn;
        el('retract').disabled = withdrawn;
        cell('current', withdrawn ? 'Withdrawn' : route, 'R900 · ' + (withdrawn ? 'No return requested' : extra));
        cell('stale', plural(stale, 'stale draft'), plural(stale + Number(!withdrawn), 'draft') + ' awaiting review');
        cell('clean', withdrawn ? '0 active drafts' : '1 active draft',
          withdrawn ? 'All pending work cancelled' : route + (paper ? ' with paper receipt' : ' for R900'));
        set('reason', story);
      }
      for (const action of ['add', 'revise', 'retract']) {
        el(action).addEventListener('click', () => {
          if (el(action).disabled) return;
          stale++;
          if (action === 'retract') {
            withdrawn = true;
            story = 'The customer withdrew the return. Every earlier draft is obsolete. Reset for a new order.';
          } else if (action === 'add') {
            paper = true;
            story = 'The receipt is new. The order and the current return route stay the same.';
          } else {
            store = true;
            story = paper ? 'The route changed. The paper receipt still applies.' :
              'The customer changed the route. The pickup draft is now obsolete.';
          }
          draw(false);
          const next = ['add','revise','retract'].map(el).find(button => !button.disabled);
          (next || el('retract').parentElement.querySelector('[data-b-reset]')).focus({preventScroll:true});
        });
      }
      return draw;
    });

    init('w5-review', ({el, cell, set}) => () => {
      const strict = el('score').value === 'strict';
      const keep = el('queue').value === 'keep';
      const update = el('update').value;
      const cancelled = update === 'retract';
      const count = cancelled ? '0 writes' : '1 write';
      const outcome = update === 'add' ? 'Receipt added.' : 'Store approved.';
      const fresh = cancelled ? '0 s · No review. Status cancelled.' : '20 s · ' + outcome;
      const stale = cancelled ? '20 s · Rejected pickup. Status stopped.' : '40 s · Old draft rejected. ' + outcome;
      cell('history', (strict && keep ? 'Fail' : 'Pass') + ' · ' + count, keep ? stale : fresh);
      cell('state', 'Pass · ' + count, fresh);
      set('reason', !keep ?
        'Both pass. Canceling the old draft saves 20 seconds even when you replay the same transcript.' : strict ?
        'The old draft fails the stricter test even though the reviewer prevented a wrong write.' :
        'Both ledgers agree. Replacing pending work saves one 20-second review.');
    });

    init('w6-workers', ({el, set, slider}) => () => {
      const overhead = slider('overhead', ' ms');
      const depends = el('task').value === 'sequential';
      const queued = el('service').value === 'one';
      el('handoff-row').hidden = !depends;
      const lost = el('handoff').value === 'lost';
      const time = (depends || queued ? 800 : 500) + overhead;
      const gap = 800 - time;
      set('elapsed', time + ' ms');
      el('elapsed-bar').style.width = (time / 1300 * 100) + '%';
      set('timing', !depends ?
        'Bars show elapsed time. The two reads still use 800 ms of combined worker time.' : lost ?
        'Team fails. “Lamp” returns a generic policy. One worker keeps Z12 and passes in the same two reads.' :
        (el('handoff').value === 'short' ?
          'Both pass. Z12 identifies the policy without the product name. Shortening the message leaves both read times unchanged.' :
          'Both pass with the full message. Which detail can you drop and still find the right policy?'));
      set('reason', (gap === 0 ? 'The designs tie.' : gap > 0 ?
        'The team saves ' + gap + ' ms.' : 'The team takes ' + (-gap) + ' ms longer.') +
        (depends ? ' The policy query needs the item code first.' : queued ?
          ' A single service slot queues the second request.' : ' Both reads can start together.'));
    });

    init('w6-sample', ({box, cell, set}) => {
      const buttons = [...box.querySelectorAll('[data-b-case]')];
      const names = 'ABCDEF';
      let outcomes;
      function draw(reset) {
        if (reset) outcomes = [true,true,true,false,true,false];
        const gains = [], losses = [];
        outcomes.forEach((pass, i) => {
          buttons[i].textContent = names[i] + (pass ? ' · Pass' : ' · Fail');
          buttons[i].setAttribute('aria-pressed', String(pass));
          if (pass && i >= 4) gains.push(names[i]);
          if (!pass && i < 4) losses.push(names[i]);
        });
        const delta = gains.length - losses.length;
        const changed = gains.length + losses.length;
        cell('passes', (4 + delta) + ' of 6', 'One worker passes 4 of 6');
        cell('gains', plural(gains.length,'case'), gains.join(', ') || 'None');
        cell('losses', plural(losses.length,'case'), losses.join(', ') || 'None');
        set('reason', 'Disagreements on ' + changed + ' of 6 cases. ' + (delta ?
          'The team is ' + Math.abs(delta * 100 / 6).toFixed(1) + ' percentage points ' +
          (delta > 0 ? 'ahead.' : 'behind.') : 'No net change in pass rate.'));
      }
      buttons.forEach((button, i) => button.addEventListener('click', () => {
        outcomes[i] = !outcomes[i];
        draw(false);
      }));
      return draw;
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once:true});
  else start();
})();
