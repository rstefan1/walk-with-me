// Chapter 7, the first of the future, as they dream of it: autumn, a ring on the mountain, a village that prepares, and a wedding.

export default {
  id: 'autumn-dance', number: 7, season: 'autumn', name: 'Toamna, nunta', song: 'wedding', gesture: 'dance', holds: true, shows: 'hands', dream: true, sheets: ['things-feast'],
  learns: 'dance', end: ['Au dansat până s-au stins felinarele, iar satul a dansat cu ei.', 'Vine iarna. Undeva, o casă veche așteaptă pe cineva.'],
  boards: [
    { id: 'ring', name: 'Întrebarea', lead: 'he', sheets: ['pair-ring'], make(b) {
      b.put('birch1', 640, { deep: 0.95, scale: 1 }).put('hay', 1500);
      b.say(-400, ['he', 'Închide ochii. Ce vezi?'], ['she', 'Pe noi doi, peste câțiva ani. E toamnă și urcăm pe munte.'], ['he', 'Văd și eu la fel.']);
      b.walk(1000).gap(230).walk(700).pile();
      b.say(60, ['she', 'De ce te tot uiți în buzunar?'], ['he', 'Eu? Nu mă uit. Caut niște trandafiri.']);
      b.errand({ flag: 'bouquet', ask: 'prinde trandafirii', text: 'Trei buchete de trandafiri roșii: unul în iarbă, unul pe scânduri și unul dincolo de pârâu. Le prind de boltă.', shows: [['roses', -120, -210, 1], ['roses', 120, -210, 1], ['roses', 0, -330, 1.1]], show: { name: 'arbour', deep: 0.99 },
        things: [{ kind: 'roses', how: 'ground', ask: 'culege trandafirii' }, { kind: 'roses', how: 'ledges', ask: 'culege trandafirii' }, { kind: 'roses', how: 'brook', ask: 'culege trandafirii' }] });
      b.quest('asked', b.targets[0].x - 300);
      b.after('asked', -300, ['she', 'Ce boltă frumoasă! Pentru cine e?'], ['he', 'Hai până sus. Îți spun acolo.']);
      b.walk(700).span(860);
      b.say(120, ['she', 'S-a lăsat ceața. Nu se mai vede drumul.'], ['he', 'Nu-i nimic. Am o întrebare și nu-mi trebuie drumul pentru ea.']);
      b.charm('mist', 'propose', 'yes', 'întreab-o');
      b.after('yes', -330, ['he', 'Vrei să mergi cu mine mai departe?'], ['she', 'Da! Oriunde duce.'], ['he', 'Și dacă plouă?'], ['she', 'Avem umbrelă.']);
      b.photo(420, 'ring', 'A zis da!', { pair: 'propose' });
      b.letter('autumn-dance', 'Să întrebi e un curaj. Să spui „da” e tot un curaj. Curajul cel mare începe a doua zi și ține toată viața.');
      b.floes(2).walk(900);
    } },

    { id: 'ribbons', name: 'Pregătirile', lead: 'she', sheets: ['pair-ring'], make(b) {
      b.put('home1', -160, { deep: 0.9 }).put('home2', 1050, { deep: 0.87 }).put('yard', 700, { deep: 0.94 });
      b.bare.push([-600, 1900]);
      b.say(-400, ['she', 'Tot satul gătește. Miroase a pâine până în vale.'], ['he', 'Și eu care credeam că facem o nuntă mică.'], ['she', 'Asta e cea mică.']);
      b.walk(1000).walk(700).floes(3);
      b.cakewalk('laid', 'Duceți tortul până la masă. Când se clatină, opriți-vă puțin. De mână merge cel mai lin.');
      const { x, x1 } = b.tasks[0];
      b.people.push({ kind: 'granny', x: x + 170, flag: 'laid', lines: ['Tortul e gata, dragii mei! Trei etaje și trei cireșe.', 'Duceți-l la masă. Fără sărituri și fără grabă!'], done: ['Fugiți, vă așteaptă lăutarii!'] });
      b.tips.push({ x0: x - 60, x1: x + 1100, text: 'cake', gone: 'laid' });
      b.scenery.push({ name: 'home1', x: x + 300, deep: 0.88, flip: true }, { name: 'church', x: x1 - 500, deep: 0.74 });
      b.quest('feast', x - 340);
      b.shut('feast');
      b.say(40, ['he', 'Ne-au legat drumul cu panglică!'], ['she', 'Așa e obiceiul. Trece doar cine dansează.']);
      b.tip(60, 420, 'dance', { gone: 'untied' });
      b.charm('ribbon', 'dance', 'untied', 'dansați', { after: 'ribbon-open' });
      b.after('untied', -320, ['she', 'M-ai călcat o singură dată.'], ['he', 'Am numărat două. Una nu ți-am spus-o.']);
      b.photo(260, 'ribbon', 'Primul dans, pe drum', { pair: 'dance' });
      b.walk(800).draw().walk(600).ledges(3);
      b.to(1250, 0).passed().gap(240).walk(500).ball();
      b.walk(800);
    } },

    { id: 'wedding', name: 'Hora', lead: 'he', last: true, wears: { she: 'she-wedding', he: 'he-wedding', pair: 'pair-wedding' }, make(b) {
      b.sky('evening');
      const lit = [[-250, -170, 170, 0.4], [270, -170, 170, 0.4]];
      b.put('church', 200, { deep: 0.8 }).put('home1', 1080, { deep: 0.9, glows: lit });
      b.bare.push([-600, 2600]);
      b.say(-400, ['he', 'Ești…'], ['she', 'Sunt cum?'], ['he', 'Am avut cuvântul. L-am pierdut când ai ieșit pe poartă.']);
      b.tip(-300, 500, 'stroll');
      b.walk(1000).walk(800).gap(230);
      b.dance('band', 'Intrați în horă și faceți pașii când inimioara ajunge în cerc: stânga, dreapta sau sus.');
      const { x } = b.tasks[0];
      b.people.push({ kind: 'player', x: x - 330, flag: 'band', lines: ['Mulți ani, tinerilor! Eu cânt, voi pășiți.', 'La horă nu se numără pașii. Se simt. Haideți!'], done: ['Așa horă n-am mai văzut! Țineți-vă bine de mână.'] });
      b.scenery.push({ name: 'drum', x: x - 440 }, { name: 'home2', x: x - 260, deep: 0.88, glows: lit }, { name: 'home1', x: x + 1300, deep: 0.9, glows: lit, flip: true });
      b.scenery.push({ name: 'lantern', x: x + 330, shines: true, glows: [[18, -164, 420, 0.7]] });
      b.tips.push({ x0: x - 160, x1: x + 160, text: 'hora', gone: 'band' });
      b.quest('music', x - 420);
      b.shut('music');
      b.say(40, ['she', 'Încă o panglică!'], ['he', 'Doamnă, îmi acordați acest dans?']);
      b.charm('ribbon', 'dance', 'free', 'dansați', { after: 'ribbon-open' });
      b.walk(700).span(860);
      for (const dx of [260, 1500, 2300]) b.put('lantern', dx, { shines: true, glows: [[18, -164, 420, 0.7]] });
      b.people.push({ kind: 'hora', dances: true, x: b.x + 880, scale: 0.94, lines: ['Hai la horă! Toată lumea, de mână!'] });
      b.scenery.push({ name: 'table', x: b.x + 1720, deep: 0.98 });
      b.bare.push([b.x, b.x + 3000]);
      b.clear.push([b.x + 400, b.x + 2400]);
      b.to(1150, 0);
      b.photo(260, 'hora', 'Hora mare', { pair: 'dance' });
      b.camera.push([b.x - 900, 1080], [b.x - 300, 1200], [b.x + 1000, 1200]);
      b.rest(620, 'dance', 'dansați', [['he', 'Ai obosit?'], ['she', 'Deloc. Încă un dans.'], ['he', 'Și după el?'], ['she', 'Încă unul.']]);
    } },
  ],
};
