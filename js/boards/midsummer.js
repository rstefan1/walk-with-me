// Chapter 6, midsummer night: yellow flowers, fireflies, a fire on the hill, and the first kiss.

export default {
  id: 'summer-kiss', number: 6, season: 'summer', name: 'Vara, primul sărut', song: 'kiss', gesture: 'kiss', holds: true, shows: 'hands',
  learns: 'kiss', end: ['În noaptea cea mai scurtă a anului s-au sărutat, iar stelele au coborât să le facă pod.', 'Oare ce urmează?'],
  boards: [
    { id: 'flowers', name: 'Noaptea de Sânziene', lead: 'she', make(b) {
      b.sky('evening');
      b.put('home1', -160, { deep: 0.9, glows: [[-250, -170, 170, 0.3]] }).put('home2', 1050, { deep: 0.86 });
      b.bare.push([-600, 1900]);
      b.say(-400, ['she', 'În seara asta, tot satul urcă pe deal, la foc.'], ['he', 'Și noi?'], ['she', 'Noi cei dintâi!']);
      b.walk(1000).walk(700).floes(2);
      b.errand({ person: 'granny', flag: 'wreaths', ask: 'dă-i florile', lines: ['De Sânziene, la fiecare poartă se pune o cunună.', 'Îmi trebuie trei mănunchiuri de flori galbene.', 'Le adunați voi pentru toată ulița?'], done: ['Uite ce cunună! Acum poate să vină noaptea.'], text: 'Florile galbene cresc pe pajiște, pe scânduri și sus, pe căpiță.', shows: [['wreath', 160, -170, 1], ['yellow', -150, 6, 1], ['yellow', -215, 8, 0.95]].slice(1).concat([['yellow', 150, 6, 1]]),
        things: [{ kind: 'yellow', how: 'ground', ask: 'culege florile' }, { kind: 'yellow', how: 'ledges', ask: 'culege florile' }, { kind: 'yellow', how: 'pile', ask: 'culege florile' }] });
      b.quest('midsummer', b.targets[0].x - 300);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'midsummer' });
      b.scenery.push({ name: 'wreath', x: b.x + 160, y: b.y - 440, needs: 'midsummer', over: true });
      b.go(b.x + 20, { until: 'midsummer' }).to(420, 0).passed();
      b.memory(300, 'wreath', 'Cununa de la poartă').walk(900);
      b.span(900).walk(700).gap(230).walk(900);
    } },

    { id: 'fireflies', name: 'Licuricii', lead: 'he', make(b) {
      b.sky('night');
      b.woods(5200);
      const from = b.x;
      b.say(-380, ['she', 'Nu văd nimic.'], ['he', 'Ține-mă de mână. Văd eu pentru amândoi.'], ['she', 'Vezi?'], ['he', 'Nu.']);
      b.walk(900).floes(3);
      b.say(40, ['she', 'Licurici! Uite cum se strâng în felinare.'], ['he', 'Aprindem și restul. Să vadă și cei care vin după noi.']);
      const lamp = (dx, y) => { const flag = 'glow' + b.levers.length; b.levers.push({ kind: 'lantern', group: 'glows', x: b.x + dx, y, flag, time: 0.7, ask: 'ține: cheamă licuricii' }); b.goals.push({ flag, x: b.x + dx, y, text: 'A rămas un felinar fără licurici.' }); b.go(b.x + dx - 30, { y, hop: y !== undefined, hold: flag }); };
      b.walk(600);
      lamp(150);
      b.to(320, 0).gap(230).ledges(2);
      lamp(650, b.high.y);
      b.to(1050, 0).passed().pile();
      lamp(150);
      b.to(320, 0).span(900);
      lamp(200);
      b.to(500, 0).passed();
      b.quest('glowing', from + 2000);
      b.memory(260, 'fireflies', 'Noi și licuricii').walk(900);
      b.ledges(2);
      b.finds.push({ kind: 'note', id: 'summer-kiss', x: b.high.x, y: b.high.y, text: 'Nu te teme de întuneric. Acolo se văd cel mai bine luminile mici.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1050, 0).passed().draw().walk(900);
    } },

    { id: 'stars', name: 'Podul de stele', lead: 'she', last: true, make(b) {
      b.sky('night');
      b.say(-380, ['he', 'Focul de pe deal s-a stins.'], ['she', 'Atunci îl aprindem noi.']);
      b.walk(900).pile().floes(2);
      const x = b.x + 420;
      b.errand({ flag: 'wood', ask: 'pune lemnele', text: 'Trei legături de lemne: una pe iarbă, una pe scânduri, una dincolo de pârâu. Le ducem la vatră.', shows: [],
        things: [{ kind: 'firewood', how: 'ground', ask: 'ia lemnele' }, { kind: 'firewood', how: 'ledges', ask: 'ia lemnele' }, { kind: 'firewood', how: 'brook', ask: 'ia lemnele' }] });
      const last = b.route.findIndex(step => step.give === 3);
      b.scenery.push({ name: 'firewood', x, needs: 'wood', gone: 'fire' }, { name: 'fire', x, needs: 'fire', shines: true, burns: true, scale: 1.4 });
      b.levers.push({ kind: 'none', x, flag: 'fire', time: 1.4, needs: 'wood', ask: 'ține: aprinde focul' });
      b.route.splice(last + 1, 0, { x: x - 40, y: b.y, hold: 'fire' });
      b.goals.push({ flag: 'fire', x, text: 'Lemnele sunt la locul lor. Acum aprindem focul!' });
      b.quest('bonfire', x - 300);
      b.finds.push({ kind: 'memory', id: 'bonfire', x: x + 230, text: 'Focul de pe deal', needs: 'fire' });
      b.route.splice(last + 2, 0, { x: x + 230, y: b.y, wait: 'memory' });
      b.walk(800);
      b.say(-260, ['she', 'Aici se termină drumul.'], ['he', 'Nu se poate. Am trecut noi peste toate.'], ['she', 'Peste toate, împreună.'], ['he', 'Pot să te sărut?'], ['she', 'Da.']);
      b.tip(100, 520, 'kiss', { gone: 'sky' });
      b.chasm('sky');
      b.say(-260, ['he', 'Mergem pe stele?'], ['she', 'Am mers.']);
      b.walk(800);
      b.rest(520, 'stars', 'întindeți-vă pe iarbă', [['she', 'Câte sunt…'], ['he', 'Le numărăm?'], ['she', 'Avem timp.'], ['he', 'Oare ce urmează?']]);
    } },
  ],
};
