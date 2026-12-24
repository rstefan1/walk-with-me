// Chapter 10, summer: the girl walks by herself, and somebody new is carried.

const BEARS = { she: { she: 'she-wrap-summer', pair: 'pair-wrap-she-summer' }, he: { he: 'he-wrap-summer', pair: 'pair-wrap-he-summer' } };

export default {
  id: 'summer-swing', number: 10, season: 'summer', name: 'Vara, în patru', song: 'family', gesture: 'swing', holds: true, shows: 'swing', dream: true, kids: ['girl'], sheets: ['things-meadow'],
  learns: 'swing', end: ['Fetița a numărat toți pașii până acasă. Au ieșit „o mie de mii”.', 'Până la toamnă, cel mic o să coboare și el din căruț.'],
  boards: [
    { id: 'strawberries', name: 'Fragii', lead: 'she', wears: BEARS.he, make(b) {
      b.put('home1', -160, { deep: 0.9 }).put('tree1', 800, { deep: 0.94 });
      b.bare.push([-600, 1000]);
      b.say(-400, ['girl', 'Merg singură!'], ['she', 'Mergi tu în față. Venim și noi.'], ['girl', 'Ba nu. Voi în față!']);
      b.walk(1000).gap(220).walk(800);
      b.errand({ person: 'granny', flag: 'jam', ask: 'dă-i fragii', lines: ['Vai, ce mare s-a făcut! Și cine doarme acolo?', 'Fac dulceață de fragi. Am uitat trei coșulețe prin poiană.', 'Mi le aduce domnișoara?'], done: ['Mulțumesc! Unul e pentru drum, dar văd că e deja mâncat.'], text: 'Un coșuleț e în iarbă, unul pe scânduri și unul dincolo de pârâu.', shows: [['berries', -150, 6, 1], ['berries', 150, 6, 1], ['berries', 255, 8, 0.95]],
        things: [{ kind: 'berries', how: 'ground', ask: 'ia fragii' }, { kind: 'berries', how: 'ledges', ask: 'ia fragii' }, { kind: 'berries', how: 'brook', ask: 'ia fragii' }] });
      b.quest('jam-done', b.targets[0].x - 300);
      b.shut('jam-done');
      b.say(60, ['girl', 'Păpădii uriașe! Vreau să suflu!'], ['he', 'Sunt prea sus pentru tine.'], ['she', 'Nu și dacă o ridicăm amândoi.']);
      b.tip(80, 520, 'swing', { gone: 'blown' });
      b.charm('dandelions', 'swing', 'blown', 'ridicați-o', { after: 'dandelions-blown' });
      b.after('blown', -300, ['girl', 'Încă o dată! Încă o dată!'], ['he', 'Încă o dată… Mă dor brațele de fericire.']);
      b.photo(380, 'dandelions', 'Una, două și… sus!');
      b.walk(800).span(860).walk(900);
    } },

    { id: 'boats', name: 'Bărcuțele', lead: 'he', wears: BEARS.she, make(b) {
      b.put('birch1', 500, { deep: 0.95 });
      b.say(-400, ['girl', 'Unde se duce apa?'], ['he', 'La mare.'], ['girl', 'Și știe drumul?'], ['she', 'Îl află mergând. Ca noi.']);
      b.walk(1000).floes(3).walk(600);
      b.stream('fleet', 'Bărcuța așteaptă la stavilă. Fugiți înaintea ei și țineți de roată, ca să treacă.');
      const { x } = b.tasks[0];
      b.tips.push({ x0: x + 130, x1: x + 1100, text: 'race', gone: 'fleet' });
      b.quest('sailing', x - 300);
      b.shut('sailing');
      b.after('sailing', 60, ['girl', 'A ajuns! Acum se duce la mare.'], ['she', 'Singură?'], ['girl', 'Nu. Am desenat pe ea patru oameni.']);
      b.floes(4);
      b.photo(260, 'boats', 'Bărcuța noastră');
      b.letter('summer-swing', 'Copiii nu țin minte ce le-ai cumpărat. Țin minte cine s-a oprit cu ei lângă o baltă.');
      b.walk(500).span(900).walk(600).charm('dandelions', 'swing', 'again', 'ridicați-o', { after: 'dandelions-blown' });
      b.draw().walk(800);
    } },

    { id: 'pram', name: 'Căruțul', lead: 'she', last: true, wears: BEARS.he, make(b) {
      b.sky('evening');
      b.put('home1', -140, { deep: 0.9, glows: [[-250, -170, 170, 0.3]] }).put('home2', 1150, { deep: 0.88 });
      b.bare.push([-600, 2200]);
      b.say(-400, ['he', 'Crește. În curând n-o să-l mai pot duce.'], ['she', 'Știu eu pe cineva care are un căruț vechi.']);
      b.walk(1000).walk(800).floes(2);
      b.errand({ person: 'granny', flag: 'mended', ask: 'repară căruțul', lines: ['Căruțul ăsta a plimbat toți copiii de pe uliță.', 'Îi lipsesc o roată, coviltirul și păturica.', 'Căutați-le, că nu s-au dus departe!'], done: ['Ca nou! Aveți grijă la vale, că prinde viteză.'], text: 'Roata e în iarbă, coviltirul pe scânduri, iar păturica dincolo de pârâu.', shows: [],
        things: [{ kind: 'pram-wheel', how: 'ground', ask: 'ia roata' }, { kind: 'pram-hood', how: 'ledges', ask: 'ia coviltirul' }, { kind: 'blanket', how: 'brook', ask: 'ia păturica' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'pram-old', x: x + 230, gone: 'mended' }, { name: 'pram', x: x + 230, needs: 'mended', shines: true });
      b.quest('rolling', x - 300);
      b.shut('rolling');
      b.say(80, ['girl', 'El când merge pe jos?'], ['he', 'La toamnă.'], ['girl', 'Atunci îl țin eu de mână.']);
      b.walk(700).span(860).walk(500).charm('dandelions', 'swing', 'last', 'ridicați-o', { after: 'dandelions-blown' });
      b.walk(700);
      b.photo(240, 'pram', 'Plimbarea de seară');
      b.put('home1', 560, { deep: 0.9, glows: [[-250, -170, 170, 0.45], [270, -170, 170, 0.45]] }).put('pram', 880);
      b.rest(620, 'swing', 'opriți-vă acasă', [['girl', 'Mai sus!'], ['she', 'Până la cer?'], ['girl', 'Nu. Până la voi.']]);
    } },
  ],
};
