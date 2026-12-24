// Chapter 5, spring again: blossom, painted eggs, and rain under one umbrella. A kiss on the cheek.

export default {
  id: 'spring-cheek', number: 5, season: 'spring', name: 'Primăvara, sărutul pe obraz', song: 'blossom', gesture: 'cheek', holds: true, shows: 'hands',
  learns: 'cheek', end: ['Primăvara, de la un sărut pe obraz, au înflorit până și crengile uscate.', 'Vine vara, cu noaptea cea mai scurtă și cu cele mai multe stele.'],
  boards: [
    { id: 'blossom', name: 'Livada înflorită', lead: 'he', make(b) {
      b.put('home2', -160, { deep: 0.9 }).put('blossom', 900, { deep: 0.95 }).put('blossom', 1790, { deep: 0.92, flip: true });
      b.bare.push([-600, 1800]);
      b.say(-400, ['she', 'Mai știi? Acum un an eram pe două maluri.'], ['he', 'Și ți-am făcut cu mâna până m-a durut umărul.']);
      b.walk(1000).floes(2).walk(700).pile();
      b.say(-300, ['he', 'Creanga asta n-a înflorit. Și fără ea nu urcăm.'], ['she', 'Stai puțin. Vino mai aproape.']);
      b.tip(60, 520, 'cheek', { gone: 'bloom1' });
      b.boughs('bloom1');
      b.say(-900, ['he', 'Cum ai făcut asta?'], ['she', 'Eu? Tu te-ai înroșit, ea a înflorit.']);
      b.memory(300, 'blossom', 'Creanga care a înflorit').walk(900);
      b.gap(230).walk(700).span(800).walk(900);
    } },

    { id: 'eggs', name: 'Ouă încondeiate', lead: 'she', make(b) {
      b.put('home1', -100, { deep: 0.9 }).put('church', 1680, { deep: 0.72 });
      b.bare.push([-600, 2000]);
      b.say(-380, ['she', 'Azi se încondeiază ouă în sat!']);
      b.walk(1000).gap(230).walk(600);
      b.errand({ person: 'granny', flag: 'painted', ask: 'pune oul în coș', lines: ['Bine ați venit! Vântul mi-a răsturnat coșul.', 'Trei ouă încondeiate s-au rostogolit prin iarbă. Mă ajutați?'], done: ['Ce mâini bune aveți! Sărbători frumoase, dragii mei!'], text: 'Oul roșu e în iarbă, cel albastru pe scânduri, iar cel galben sus, pe stâncă.', show: { name: 'basket', gone: 'never' }, shows: [['egg-red', -34, -62, 0.7], ['egg-blue', 2, -68, 0.7], ['egg-gold', 36, -62, 0.7]],
        things: [{ kind: 'egg-red', how: 'ground', ask: 'ia oul roșu' }, { kind: 'egg-blue', how: 'ledges', ask: 'ia oul albastru' }, { kind: 'egg-gold', how: 'pile', ask: 'ia oul galben' }] });
      const x = b.targets[0].x;
      b.people[0].x = x + 150;
      b.scenery.push({ name: 'home2', x: x + 500, deep: 0.9 }, { name: 'home1', x: x + 1900, deep: 0.88, flip: true });
      b.quest('feast', x - 300);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'feast' });
      b.go(b.x + 20, { until: 'feast' }).to(420, 0).passed();
      b.memory(300, 'eggs', 'Trei ouă încondeiate').walk(900);
      b.people.push({ kind: 'lad', x: b.x + 260, lines: ['Sus, pe stâncă, e o scrisoare!', 'Eu n-ajung. Zice mama că numai îndrăgostiții ajung.'] });
      b.to(500, 0);
      b.boughs('bloom2');
      b.ledges(2);
      b.finds.push({ kind: 'note', id: 'spring-cheek', x: b.high.x, y: b.high.y, text: 'Lucrurile mici nu sunt mici. Un ceai, o glumă, un sărut pe obraz înainte de plecare.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1050, 0).passed().draw().walk(900);
    } },

    { id: 'umbrella', name: 'O singură umbrelă', lead: 'he', last: true, rainbow: 'dry', sheets: ['things-rain'], make(b) {
      const from = b.x;
      b.say(-380, ['he', 'Vine ploaia. Și avem o singură umbrelă.'], ['she', 'Ce ghinion…']);
      b.tip(100, 800, 'umbrella');
      b.walk(1000).walk(800).gap(230);
      b.say(60, ['she', 'Vântul ne întoarce umbrela pe dos!'], ['he', 'Fugim din foișor în foișor, între două rafale.']);
      b.roofs('sheltered', 'Stați sub acoperiș cât ține rafala. Când se mai domolește, fugiți la următorul.', 5);
      const huts = b.tasks[0].huts;
      b.tips.push({ x0: huts[0] - 200, x1: huts[1] - 200, text: 'gusts', gone: 'sheltered' });
      b.quest('safe', huts[0] - 200);
      b.walk(600);
      b.storms.push({ kind: 'rain', x0: from - 200, x1: huts[4] + 700, calm: 'dry', share: 0.35 }, { kind: 'rain', x0: huts[4] + 200, x1: b.x + 9000, calm: 'dry' });
      b.say(-100, ['he', 'Ține-te bine! Ne ia vântul!'], ['she', 'Atunci să ne ia pe amândoi!']);
      b.tip(-60, 420, 'fly');
      b.flight('dry');
      b.say(-260, ['she', 'Am zburat! Și uite, s-a oprit ploaia.']);
      b.memory(200, 'rainbow', 'Curcubeul de după').walk(900);
      b.go(b.x - 700, { wait: 'memory' });
      b.boughs('bloom3');
      b.rest(520, 'cheek', 'opriți-vă aici', [['he', 'Putem închide umbrela.'], ['she', 'Putem.'], ['he', 'Dar mai stai puțin aproape.']]);
    } },
  ],
};
