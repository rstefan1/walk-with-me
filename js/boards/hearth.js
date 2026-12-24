// Chapter 8, winter: an old house that nobody wanted, wood for its stove, and a cradle that is still empty.

const LIT = [[-250, -170, 190, 0.45], [-90, -170, 190, 0.45], [270, -170, 190, 0.45]];

export default {
  id: 'winter-home', number: 8, season: 'winter', name: 'Iarna, casa lor', song: 'hearth', gesture: 'caress', holds: true, shows: 'hands', dream: true,
  learns: 'caress', end: ['Casa s-a încălzit repede. Fereastra lor se vede acum din toată valea.', 'Lângă sobă, un leagăn gol așteaptă primăvara.'],
  boards: [
    { id: 'old-house', name: 'Casa veche', lead: 'she', sheets: ['things-house'], make(b) {
      b.say(-400, ['she', 'Uite o casă. N-are pe nimeni.'], ['he', 'Încă n-are.']);
      b.walk(1000).gap(230).walk(700).pile();
      b.errand({ flag: 'mended', ask: 'repară casa', text: 'Ne trebuie scânduri, o fereastră nouă și lada cu unelte. Una e pe zăpadă, una pe scânduri și una sus, pe lemne.', shows: [['board', 150, 6, 1], ['tools', -150, 6, 1], ['pane', 270, 6, 1]],
        things: [{ kind: 'board', how: 'ground', ask: 'ia scândurile' }, { kind: 'pane', how: 'ledges', ask: 'ia fereastra' }, { kind: 'tools', how: 'pile', ask: 'ia uneltele' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'old-home', x: x + 40, deep: 0.95, gone: 'mended' }, { name: 'new-home', x: x + 40, deep: 0.95, needs: 'mended', shines: true, glows: LIT, smokes: [250, -800] });
      b.talks.push({ x: x - 560, lines: [['he', 'Acoperișul e spart, ferestrele bătute în scânduri…'], ['she', 'Și e a noastră.']] });
      b.quest('roof', x - 500);
      b.finds.push({ kind: 'memory', id: 'old-house', x: x + 230, text: 'Casa noastră', needs: 'mended' });
      b.route.splice(b.route.findIndex(step => step.give === 3) + 1, 0, { x: x + 230, y: b.y, wait: 'memory' });
      b.shut('roof');
      b.storms.push({ x0: b.x - 200, x1: b.x + 2600, calm: 'calm' });
      b.woods(2200);
      b.say(200, ['she', 'Viscolul vine iar. Și acoperișul e atât de nou…'], ['he', 'Uită-te la mine. Doar la mine.']);
      b.tip(300, 700, 'caress', { gone: 'calm' });
      b.walk(400).charm('drift', 'caress', 'calm', 'mângâiere', { half: 150, high: 430 });
      b.after('calm', -300, ['she', 'S-a oprit.'], ['he', 'Se mai oprește și viscolul, dacă are cine să te țină de obraz.']);
      b.walk(900).floes(2).walk(800);
    } },

    { id: 'stove', name: 'Focul din sobă', lead: 'he', sheets: ['things-house'], make(b) {
      b.sky('evening');
      b.woods(4200);
      b.say(-400, ['he', 'Prima noastră iarnă în casa noastră.'], ['she', 'Și primul nostru frig în casa noastră.'], ['he', 'Aduc lemne!']);
      b.walk(1000).floes(3).walk(600);
      b.storms.push({ x0: b.x, x1: b.x + 2400, calm: 'still' });
      b.walk(500).charm('drift', 'caress', 'still', 'mângâiere', { half: 150, high: 430 });
      b.walk(700).draw();
      b.letter('winter-home', 'O casă nu se face din scânduri. Se face din cine aprinde focul și din cine lasă lumina aprinsă până ajungi.');
      b.gap(240);
      b.scaffold('roofed', 'Urcă pe schelă și fugi unde cade scândura. Șase scânduri și acoperișul e gata.');
      const deck = b.tasks[0].x, x = b.x + 60;
      b.say(-1500, ['he', 'Prin acoperiș se văd stelele.'], ['she', 'Frumos. Și frig. Urcă tu, ți le arunc eu.']);
      b.tips.push({ x0: deck - 700, x1: deck + 380, text: 'catch', gone: 'roofed' });
      b.go(deck + 560).to(700, 0);
      b.levers.push({ kind: 'none', x, flag: 'warm', time: 1.4, needs: 'roofed', ask: 'ține: aprinde soba' });
      b.goals.push({ flag: 'warm', x, text: 'Acoperișul e gata. Acum aprindem soba!' });
      b.scenery.push({ name: 'new-home', x: x + 20, deep: 0.95, patch: 'roofed', gone: 'warm' }, { name: 'new-home', x: x + 20, deep: 0.95, patch: 'roofed', needs: 'warm', shines: true, glows: LIT, smokes: [250, -800] });
      b.finds.push({ kind: 'memory', id: 'stove', x: x + 230, text: 'Primul fum din hornul nostru', needs: 'warm' });
      b.go(x - 40, { hold: 'warm' }).go(x + 230, { wait: 'memory' }).go(b.x - 60);
      b.bare.push([deck, b.x + 200]);
      b.quest('stove', deck - 760);
      b.after('stove', -300, ['she', 'Uite, iese fum din hornul nostru.'], ['he', 'Cel mai frumos fum pe care l-am văzut.']);
      b.shut('stove');
      b.ball();
      b.walk(900);
    } },

    { id: 'cradle', name: 'Leagănul gol', lead: 'she', last: true, sheets: ['things-cradle'], make(b) {
      b.sky('evening');
      b.put('home1', -160, { deep: 0.9, glows: [[-250, -170, 170, 0.4]] });
      b.bare.push([-600, 900]);
      b.say(-400, ['she', 'Bunica ne-a chemat. A găsit ceva în pod.'], ['he', 'Ce anume?'], ['she', 'N-a vrut să spună. Dar râdea.']);
      b.walk(1000).gap(230).walk(700);
      b.errand({ person: 'grandmother', flag: 'whole', ask: 'pune la leagăn', lines: ['Uite leagănul în care v-am legănat pe toți.', 'O scândură, păturica și căluțul s-au rătăcit prin zăpadă.', 'Le găsiți voi?'], done: ['Luați-l acasă, dragii mei. Se umple el singur.'], text: 'Scândura e pe drum, păturica pe scânduri, iar căluțul sus, pe lemne.', shows: [['blanket', 170, 6, 1], ['horse', 300, 8, 1], ['board', -150, 6, 1]],
        things: [{ kind: 'board', how: 'ground', ask: 'ia scândura' }, { kind: 'blanket', how: 'ledges', ask: 'ia păturica' }, { kind: 'horse', how: 'pile', ask: 'ia căluțul' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'home2', x: x - 200, deep: 0.9, glows: [[-250, -170, 170, 0.4], [270, -170, 170, 0.4]], smokes: [250, -800] }, { name: 'cradle', x: x + 450, needs: 'whole', shines: true });
      b.quest('gift', x - 300);
      b.shut('gift');
      b.sky('night');
      b.woods(2600);
      b.storms.push({ x0: b.x - 200, x1: b.x + 2600, calm: 'hush' });
      b.say(80, ['he', 'Bate vântul tare. Ți-e frig?'], ['she', 'Puțin. Nu de vânt.']);
      b.walk(500).charm('drift', 'caress', 'hush', 'mângâiere', { half: 150, high: 430 });
      b.after('hush', -300, ['she', 'O să ne pricepem?'], ['he', 'La început, nu. Dar o să fim doi.']);
      b.walk(700).span(860).walk(800);
      b.pin().to(1500, 0);
      const home = b.x - 700;
      b.bare.push([home - 800, home + 1000]);
      b.clear.push([home - 700, home + 900]);
      b.scenery.push({ name: 'room', x: home, shines: true, glows: [[-380, -60, 300, 0.5], [190, -470, 320, 0.45]] }, { name: 'cradle', x: home + 330 }, { name: 'horse', x: home + 505, scale: 0.8 });
      b.finds.push({ kind: 'memory', id: 'cradle', x: home - 80, text: 'Camera noastră' });
      b.go(home - 80, { wait: 'memory' });
      b.camera.push([home - 900, 1080], [home - 300, 1160], [home + 900, 1160]);
      b.seats.push({ x: home + 130, y: b.y, pair: 'caress', flag: 'home', ask: 'opriți-vă lângă leagăn', lines: [['she', 'E gol.'], ['he', 'Nu pentru mult timp.'], ['she', 'De unde știi?'], ['he', 'L-ai legănat de trei ori de când am intrat.']] });
      b.go(home + 100, { act: 'sit' });
    } },
  ],
};
