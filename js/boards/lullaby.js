// Chapter 9, spring: there are three of them now. The one who comes along carries the little girl, so nothing here has to be climbed.

const BEARS = { she: { she: 'she-wrap-spring', pair: 'pair-wrap-she-spring' }, he: { he: 'he-wrap-spring', pair: 'pair-wrap-he-spring' } };

export default {
  id: 'spring-forehead', number: 9, season: 'spring', name: 'Primăvara, în trei', song: 'lullaby', gesture: 'forehead', holds: true, shows: 'forehead', dream: true, sheets: ['things-nursery'],
  learns: 'forehead', end: ['Au învățat să meargă încet, să vorbească în șoaptă și să râdă fără zgomot.', 'Vara, ea o să meargă singură. Iar în brațe o să fie altcineva.'],
  boards: [
    { id: 'three', name: 'Prima primăvară', lead: 'he', wears: BEARS.she, make(b) {
      b.put('home2', -160, { deep: 0.9 }).put('blossom', 900, { deep: 0.95 }).put('blossom', 1700, { deep: 0.92, flip: true });
      b.bare.push([-600, 2100]);
      b.say(-400, ['she', 'Ssst. A adormit.'], ['he', 'N-am zis nimic.'], ['she', 'Ai gândit tare.']);
      b.walk(1000).walk(800).floes(2);
      b.errand({ flag: 'cozy', ask: 'pune în leagăn', text: 'Păturica e pe iarbă, ursulețul pe scânduri, iar zornăitoarea dincolo de pârâu. Le punem în leagăn.', shows: [['blanket', 150, 6, 1], ['bear', -150, 8, 1], ['rattle', 235, 6, 1]], show: { name: 'cradle' },
        things: [{ kind: 'blanket', how: 'ground', ask: 'ia păturica' }, { kind: 'bear', how: 'ledges', ask: 'ia ursulețul' }, { kind: 'rattle', how: 'brook', ask: 'ia zornăitoarea' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'blossom', x: x - 90, deep: 0.97, scale: 1.3 });
      b.talks.push({ x: x - 420, lines: [['he', 'I-am făcut leagănul sub cireș.'], ['she', 'Îi mai trebuie o păturică. Și un prieten.']] });
      b.quest('nest', x - 300);
      b.shut('nest');
      b.after('nest', 60, ['he', 'Cu cine seamănă?'], ['she', 'Când doarme, cu mine. Când plânge, cu tine.']);
      b.walk(700).span(860);
      b.say(60, ['she', 'S-a lăsat ceața. O s-o trezească răcoarea.'], ['he', 'Vino mai aproape.']);
      b.tip(80, 500, 'forehead', { gone: 'clear' });
      b.charm('mist', 'forehead', 'clear', 'sărut pe frunte');
      b.photo(360, 'three', 'În trei');
      b.walk(900).floes(3).walk(800);
    } },

    { id: 'lullaby', name: 'Cântecul de leagăn', lead: 'she', wears: BEARS.he, make(b) {
      b.put('home1', -160, { deep: 0.9 }).put('lilac', 700, { deep: 0.95 });
      b.bare.push([-600, 1200]);
      b.say(-400, ['he', 'Acum o duc eu.'], ['she', 'Știi vreun cântec?'], ['he', 'Unul. Dar i-am uitat cuvintele.'], ['she', 'Nici nu-i trebuie cuvinte.']);
      b.walk(1000).gap(220).walk(700);
      b.say(60, ['she', 'Nu vrea să adoarmă.'], ['he', 'Îi arătăm cum se face. Întâi adoarme ursulețul.']);
      b.tip(80, 700, 'rock');
      const from = b.x;
      b.rock('swing', 420, 'bear', 'leagănă ursulețul', 'Ursulețul e încă treaz. Să-l legănăm!');
      b.rock('bell', 300, 'bell-a', 'sună încet', 'Clopotul știe și el cântecul. Îl sunăm încet.');
      b.floes(2);
      b.rock('bell', 300, 'bell-b', 'sună încet', 'A mai rămas un clopot care n-a cântat.');
      b.rock('cradle', 360, 'rocked', 'leagănă', 'Acum leagănul.');
      b.quest('asleep', from + 60);
      b.shut('asleep');
      b.after('asleep', 40, ['he', 'A adormit.'], ['she', 'Mergem pe vârfuri.']);
      b.photo(420, 'lullaby', 'A adormit');
      b.walk(700).span(900).walk(600);
      b.letter('spring-forehead', 'Cel mai greu lucru din lume cântărește trei kilograme și ceva. Și tot tu te simți mai ușor când îl ții în brațe.');
      b.draw().walk(800);
    } },

    { id: 'moon', name: 'Noaptea albă', lead: 'he', last: true, wears: BEARS.she, moon: 'moonrise', make(b) {
      b.sky('night');
      b.woods(1500);
      b.say(-400, ['she', 'E trecut de miezul nopții.'], ['he', 'Ea crede că e dimineață.'], ['she', 'Atunci ne plimbăm.']);
      b.walk(900);
      const from = b.x, lamp = dx => b.lamp(dx, 'awake', 'aprinde felinarul', 'A rămas un felinar stins.');
      lamp(160);
      b.to(420, 0).floes(2);
      lamp(160);
      b.to(420, 0).span(900);
      lamp(200);
      b.to(420, 0).gap(220).walk(500);
      lamp(160);
      b.to(460, 0).passed();
      b.quest('road-lit', from);
      b.shut('road-lit');
      b.say(40, ['he', 'De aici nu mai sunt felinare.'], ['she', 'Și luna s-a ascuns după deal.'], ['he', 'Vino să-ți spun ceva, la ureche.']);
      b.walk(400).charm('mist', 'forehead', 'moonrise', 'sărut pe frunte');
      b.after('moonrise', -300, ['she', 'S-a întors luna!'], ['he', 'Și a adormit cineva.']);
      b.photo(360, 'moon', 'Noaptea albă');
      b.walk(700).floes(2).walk(600);
      b.put('home2', 640, { deep: 0.9, glows: [[-250, -170, 170, 0.4], [270, -170, 170, 0.4]] }).put('blossom', 1080, { deep: 0.96 });
      b.rest(620, 'forehead', 'opriți-vă acasă', [['she', 'Mâine o luăm de la capăt.'], ['he', 'Și poimâine.'], ['she', 'Ce bine.']]);
    } },
  ],
};
