// Chapter 3, autumn: apples, a mill, and hanging bridges that can be crossed only hand in hand.

export default {
  id: 'autumn-hands', number: 3, season: 'autumn', name: 'Toamna, de mână', song: 'autumn', gesture: 'hands', holds: true, shows: 'hands',
  learns: 'hands', end: ['Toamna au învățat că unele drumuri se trec numai de mână.', 'Acum vine frigul, iar în pădure e o cabană cu o lumină.'],
  boards: [
    { id: 'apples', name: 'Livada', lead: 'he', make(b) {
      b.put('home1', -160, { deep: 0.9 }).put('appletree', 900, { deep: 0.95 }).put('appletree', 1500, { deep: 0.92, flip: true }).put('pumpkins', 640);
      b.bare.push([-600, 1900]);
      b.say(-400, ['he', 'Miroase a mere până la noi în sat.'], ['she', 'Bunica a zis că ne dă și nouă, dacă o ajutăm.']);
      b.walk(1000).gap(230).walk(600);
      b.errand({ person: 'granny', flag: 'picked', ask: 'dă-i merele', lines: ['Bine ați venit, dragii mei!', 'Am trei coșuri de mere prin livadă. Mi le aduceți?'], done: ['Mulțumesc! Luați și voi câte un măr, pentru drum.'], text: 'Un coș e sub pom, unul pe scânduri și unul sus, pe stâncă.', shows: [['apples', -150, 6, 1], ['apples', -260, 8, 0.95], ['apples', 150, 6, 1]],
        things: [{ kind: 'apples', how: 'ground', ask: 'ia merele' }, { kind: 'apples', how: 'ledges', ask: 'ia merele' }, { kind: 'apples', how: 'pile', ask: 'ia merele' }] });
      const x = b.targets[0].x;
      for (const [dx, deep, flip] of [[-240, 0.95], [420, 0.93, true], [1000, 0.95], [1700, 0.92, true]]) b.scenery.push({ name: 'appletree', x: x + dx, deep, flip });
      b.quest('orchard', x - 300);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'orchard' });
      b.go(b.x + 20, { until: 'orchard' }).to(420, 0).passed();
      b.say(-60, ['she', 'Ce dovleac! Și drumul e închis cu paie.'], ['he', 'Îl împingem până sus și face el restul.']);
      b.tip(60, 420, 'pumpkin');
      b.ball();
      b.say(-60, ['she', 'Se leagănă! Singură nu trec.'], ['he', 'Nici eu. Dă-mi mâna.']);
      b.tip(-80, 420, 'hands');
      b.walk(600).span(760);
      b.memory(160, 'first-hands', 'Prima dată de mână').walk(900);
      b.go(b.x - 740, { wait: 'memory' });
    } },

    { id: 'mill', name: 'Moara de apă', lead: 'she', make(b) {
      b.say(-380, ['she', 'Nu trebuie să-mi dai drumul, să știi.'], ['he', 'Nici nu voiam.']);
      b.woods(700);
      b.walk(900).floes(3).walk(600).span(900);
      b.sluice('grain', 'Ține roata: apa duce sacul pe jgheab. Oprește apa din timp, ca sacul să stea deasupra trapei.', { picture: 'sack' });
      const x = b.tasks[0].x;
      b.people.push({ kind: 'miller', x: x - 440, flag: 'grain', lines: ['Sacii vin pe apă, dar n-am decât două mâini!', 'Dați drumul la apă, îi prind eu sub trapă!', 'Trei saci și pornesc moara.'], done: ['Auziți cum cântă roata? Mulțumesc!'] });
      b.tips.push({ x0: x - 200, x1: x + 260, text: 'sluice', gone: 'grain' });
      b.scenery.push({ name: 'mill', x: x - 1060, deep: 0.97, spins: 'mill-wheel', at: [560, -270], when: 'grain' });
      b.quest('mill', x - 760);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'mill' });
      b.go(b.x + 20, { until: 'mill' }).to(420, 0).passed();
      b.memory(300, 'mill', 'Când a pornit moara').walk(900);
      b.draw().walk(500).ledges(2);
      b.finds.push({ kind: 'note', id: 'autumn-hands', x: b.high.x, y: b.high.y, text: 'Când ții pe cineva de mână, amândoi mergeți puțin mai încet. Și ajungeți mult mai departe.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1050, 0).passed().walk(900);
    } },

    { id: 'footbridge', name: 'Puntea', lead: 'he', last: true, make(b) {
      b.sky('evening');
      b.woods(1500);
      b.say(-380, ['she', 'Se întunecă devreme toamna.'], ['he', 'Pe aici sunt felinare. Le aprindem din mers.']);
      const lamp = dx => { const flag = 'lamp' + b.levers.length; b.levers.push({ kind: 'lantern', x: b.x + dx, flag, time: 0.5, ask: 'ține: aprinde felinarul' }); b.go(b.x + dx - 30, { hold: flag }); };
      b.walk(700);
      lamp(150);
      b.to(300, 0).span(800);
      lamp(150);
      b.to(300, 0).pile().gap(230);
      b.say(80, ['he', 'Puntea asta e ruptă. Lipsesc trei scânduri.'], ['she', 'Le găsim. Doar n-o să ne întoarcem!']);
      b.errand({ flag: 'planks', ask: 'așază scândura', text: 'O scândură e pe frunze, una sus și una dincolo de pârâu. Le aducem la grămadă și reparăm puntea.', shows: [['board', 0, 0, 1], ['board', 10, -28, 1], ['board', -8, -56, 1]],
        things: [{ kind: 'board', how: 'ground', ask: 'ia scândura' }, { kind: 'board', how: 'ledges', ask: 'ia scândura' }, { kind: 'board', how: 'brook', ask: 'ia scândura' }] });
      b.quest('repaired', b.targets[0].x - 300);
      b.after('repaired', -300, ['she', 'Ține?'], ['he', 'Dacă mă ții tu pe mine, ține și ea.']);
      b.walk(500);
      b.go(b.x - 60, { until: 'repaired' });
      b.span(1200, 'repaired');
      lamp(200);
      b.to(300, 0);
      b.memory(200, 'footbridge', 'Puntea, trecută împreună').walk(800);
      b.go(b.x - 600, { wait: 'memory' });
      b.put('lantern', 700, { shines: true, glows: [[18, -164, 420, 0.7]] });
      b.rest(520, 'hands', 'opriți-vă aici', [['he', 'Am trecut puntea. Poți să-mi dai drumul acum.'], ['she', 'Știu.'], ['he', 'Nu-mi dai drumul?'], ['she', 'Nu.']]);
    } },
  ],
};
