// Chapter 1, spring: two villages and a river between them. They see each other for the first time, and wave.

/** What stands on the far bank, without any meaning: [name, dx from the pen, scale]. */
const beyond = (b, list) => { for (const [name, x, scale, flip] of list) b.apart.things.push({ name, x, scale, flip }); };

export default {
  id: 'spring-apart', number: 1, season: 'spring', name: 'Primăvara, departe', song: 'spring', gesture: 'wave', apart: true,
  learns: 'wave', end: ['Primăvara s-au văzut pentru prima oară, peste un râu.', 'Vara îi așteaptă la fân, pe același mal.'],
  boards: [
    { id: 'banks', name: 'Două maluri', lead: 'he', make(b) {
      b.put('home1', -160, { deep: 0.9 }).put('yard', 640, { deep: 0.92 });
      b.bare.push([-600, 1500]);
      beyond(b, [['home2', 1500, 0.62], ['birch1', 2300, 0.6], ['blossom', 3050, 0.62], ['bush1', 3500, 0.6], ['tree1', 5200, 0.62], ['home1', 6900, 0.62], ['blossom', 7900, 0.62], ['lilac', 8800, 0.6], ['birch1', 9800, 0.62]]);
      b.say(-420, ['he', 'Ce dimineață frumoasă! Doar râul ăsta îmi stă mereu în cale.']);
      b.tip(-500, 300, 'move');
      b.walk(1000);
      b.say(-150, ['she', 'Bună dimineața! Și tu mergi la pod?'], ['he', 'Da! Mergem amândoi, fiecare pe malul lui?'], ['she', 'Mergem!']);
      b.memory(420, 'first-sight', 'Prima dată când ne-am văzut').walk(900);
      b.tip(-60, 260, 'jump');
      b.gap(210).walk(800);
      b.storms.push({ kind: 'mist', x0: b.x - 700, x1: b.x + 1500, calm: 'clear' });
      b.say(-300, ['he', 'S-a lăsat ceața. Nu te mai văd!'], ['she', 'Fă-mi cu mâna, ca să știu unde ești!']);
      b.tip(60, 420, 'wave', { gone: 'clear' });
      b.charm('mist', 'wave', 'clear', 'fă-i cu mâna');
      b.say(-200, ['she', 'Acum te văd!']);
      b.walk(700).ledges(2).to(1050, 0).passed();
      b.say(-40, ['she', 'Poarta mea e închisă, iar roata ei e pe malul tău.'], ['he', 'O învârt eu!']);
      b.tip(40, 420, 'trade');
      b.trade();
      b.say(-250, ['he', 'Și a mea s-a deschis! Ne deschidem drumul unul altuia.']);
      b.walk(900).gap(230).walk(700).trade('wheel');
      b.walk(1100).walk(700);
    } },

    { id: 'bells', name: 'Clopotele din ceață', lead: 'she', make(b) {
      beyond(b, [['tree1', 700, 0.62], ['blossom', 1500, 0.62], ['sheep', 2100, 0.5], ['sheep', 2300, 0.45, true], ['bush1', 2900, 0.6], ['birch1', 4000, 0.62], ['tree2', 5200, 0.62], ['blossom', 6100, 0.62], ['home2', 7600, 0.62], ['lilac', 8600, 0.6], ['sheep', 9400, 0.5], ['blossom', 10400, 0.62], ['birch1', 11800, 0.62]]);
      b.say(-380, ['she', 'Cum te-ai trezit așa devreme?'], ['he', 'Am vrut să te mai văd o dată.']);
      b.walk(900).floes(2).walk(600);
      const from = b.x;
      b.say(120, ['he', 'Iar ceață! Ascultă, sunt clopote pe malul tău.'], ['she', 'Le trag eu. Tu vino după sunet!']);
      b.tip(300, 900, 'bell');
      const ring = (dx, y) => { const flag = 'bell' + b.levers.length; b.levers.push({ kind: 'bell', group: 'bells', x: b.x + dx, y, flag, time: 0.9, ask: 'ține: trage clopotul' }); b.goals.push({ flag, x: b.x + dx, y, text: 'Mai e un clopot pe care nu l-am auzit.' }); b.go(b.x + dx - 30, { y, hop: y !== undefined, hold: flag }); };
      b.walk(600);
      ring(260);
      b.to(600, 0).gap(230).walk(600).ledges(2);
      ring(650, b.high.y);
      b.to(1050, 0).passed().floes(3);
      ring(240);
      b.to(600, 0).passed();
      b.quest('found', from + 400);
      b.storms.push({ kind: 'mist', x0: from - 100, x1: b.x + 1500, by: 'bells', calm: 'found' });
      b.memory(300, 'three-bells', 'Trei clopote și o voce').to(700, 0);
      b.go(b.x - 400, { wait: 'memory' });
      b.say(-200, ['he', 'Am ajuns! Te-am auzit tot drumul.']);
      b.walk(700).trade().walk(600);
      b.ledges(2);
      b.finds.push({ kind: 'note', id: 'spring-apart', x: b.high.x, y: b.high.y, text: 'Uneori, omul potrivit merge deja în aceeași direcție. Doar că pe celălalt mal. Fă-i cu mâna.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1050, 0).passed().walk(900);
    } },

    { id: 'broken-bridge', name: 'Podul', lead: 'he', last: true, make(b) {
      b.sky('evening');
      beyond(b, [['blossom', 800, 0.62], ['tree1', 1700, 0.62], ['home1', 3000, 0.62], ['birch1', 4100, 0.62], ['blossom', 5000, 0.62], ['bush1', 5800, 0.6], ['tree2', 6900, 0.62], ['church', 8300, 0.55], ['blossom', 9300, 0.62]]);
      b.say(-380, ['she', 'Podul e după pădurice. Oare îl mai ține apa?'], ['he', 'Aflăm împreună.']);
      b.walk(800).trade('wheel').walk(600).floes(2);
      b.say(40, ['he', 'Podul s-a rupt! Lipsesc trei bușteni.'], ['she', 'Adună-i tu. Eu țin frânghia de aici!']);
      b.errand({ flag: 'logs', ask: 'așază bușteanul', text: 'Un buștean e pe iarbă, unul sus pe scânduri și unul dincolo de pârâu. Îi aduc pe rând la pod.', shows: [['log', 0, -112, 0.66], ['log', 6, -86, 0.76], ['log', -4, -56, 0.86]], show: { name: 'river-bridge', gone: 'bridge' },
        things: [{ kind: 'log', how: 'ground', ask: 'ia bușteanul', scale: 0.8 }, { kind: 'log', how: 'ledges', ask: 'ia bușteanul', scale: 0.8 }, { kind: 'log', how: 'brook', ask: 'ia bușteanul', scale: 0.8 }] });
      b.quest('bridge', b.targets[0].x - 300);
      b.scenery.push({ name: 'river-bridge-mended', x: b.targets[0].x, needs: 'bridge' });
      b.storms.push({ kind: 'mist', x0: b.x + 200, x1: b.x + 2600, calm: 'dusk' });
      b.after('bridge', -300, ['she', 'Am legat și eu capătul de aici. Mai e un pic de ceață.'], ['he', 'Știu ce avem de făcut!']);
      b.charm('mist', 'wave', 'dusk', 'fă-i cu mâna');
      b.memory(260, 'evening-river', 'Seara, pe două maluri').walk(800);
      b.go(b.x - 540, { wait: 'memory' });
      b.rest(500, null, 'oprește-te aici', [['she', 'Mâine urc la fân, peste deal.'], ['he', 'La fân? Și eu!'], ['she', 'Atunci… ne vedem pe același mal.']]);
    } },
  ],
};
