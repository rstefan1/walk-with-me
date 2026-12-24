// Chapter 4, winter: a storm, a sled, carollers, and a cabin with a light. They learn to warm each other.

/** From `x0` on the mission waits to be done; `at` is where its end is celebrated. */
const mission = (b, id, x0, at) => { b.mission = { id, x0, at }; };

export default {
  id: 'winter-hug', number: 4, season: 'winter', name: 'Iarna, îmbrățișarea', song: 'winter', gesture: 'hug', holds: true, shows: 'hands', learns: 'hug',
  end: ['Iarna i-a învățat să se încălzească unul pe altul.', 'În primăvară se topește zăpada, iar drumul merge mai departe.'],
  boards: [
    { id: 'storm', name: 'Viscolul', lead: 'she', make(b) {
      b.put('home1', -60, { deep: 0.9 }).put('home2', 1330, { deep: 0.86, glows: [[-250, -170, 170, 0.35], [270, -170, 170, 0.35]], smokes: [250, -800] }).put('church', 2700, { deep: 0.7 }).put('yard', 640, { deep: 0.92 });
      b.bare.push([-600, 2300]);
      b.say(-380, ['she', 'Ninge frumos! Mergem până la cabana din pădure?'], ['he', 'Mergem! Facem focul și bem un ceai cald.']);
      b.tip(-500, 300, 'move');
      b.walk(1000);
      b.put('snowman', 330).memory(560, 'snowman', 'Omul nostru de zăpadă').walk(1000);
      b.tip(-60, 260, 'jump');
      b.gap(210).walk(700);
      b.say(-420, ['she', 'E prea înalt pentru mine.'], ['he', 'Dar nu și pentru noi doi. Te ridic eu, iar tu mă tragi după tine.']);
      b.pile();
      // The storm: four lanterns show the way.
      const from = b.x;
      b.woods(5200);
      b.say(260, ['she', 'Nu se mai vede poteca!'], ['he', 'Uite, sunt felinare pe margine. Le aprindem și ajungem.']);
      b.tip(560, 1100, 'light');
      const light = (dx, y) => { b.levers.push({ kind: 'lantern', group: 'lanterns', x: b.x + dx, y, flag: 'lantern' + b.levers.length, time: 0.5, ask: 'ține: aprinde felinarul' }); b.goals.push({ flag: 'lantern' + (b.levers.length - 1), x: b.x + dx, y, text: 'Mai e un felinar stins. Să-l aprindem și pe acela.' }); b.go(b.x + dx - 30, { y, hop: y !== undefined, hold: 'lantern' + (b.levers.length - 1) }); };
      b.walk(700);
      light(160);
      b.to(300, 0).gap(250).to(150, -40);
      b.ledges(2);
      light(660, b.high.y);
      b.to(1050, 0).passed().gap(240);
      light(200);
      b.to(500, 60).walk(700);
      light(120);
      b.to(500, 0).passed();
      mission(b, 'path', from + 500, b.x);
      b.storms.push({ x0: from - 200, x1: b.x + 2600, by: 'lanterns', calm: 'thaw' });
      b.to(500, 0);
      b.say(-120, ['she', 'Gheața a închis poteca. Și mi-e tare frig…'], ['he', 'Vino lângă mine.']);
      b.tip(120, 520, 'hug', { needs: 'path', gone: 'thaw' });
      b.ice('thaw', { needs: undefined });
      b.say(-160, ['he', 'S-a topit!'], ['she', 'Mi-a trecut și frigul.']);
      b.tip(80, 700, 'stroll');
      b.walk(1100).walk(700);
    } },

    { id: 'carols', name: 'Colindătorii', lead: 'he', make(b) {
      b.sky('evening');
      b.woods(300);
      b.say(-380, ['he', 'O sanie! Au uitat-o copiii din vale.'], ['she', 'Le-o ducem noi. Pe derdeluș!']);
      b.to(500, 0);
      b.tip(-60, 420, 'sled');
      b.sledge([[700, 260], [620, 40, 'hearts'], [640, 90, 'heap'], [760, 330, 'hearts'], [520, -70], [620, 200, 'heap'], [700, 300, 'hearts'], [520, -50], [560, 40, 'heap'], [820, 260, 'hearts'], [600, -60]], 'arrived');
      // The village: the wind has scattered what the carollers need.
      const x = b.pin().x, y = b.y;
      b.put('home1', 420, { deep: 0.9, glows: [[-250, -170, 170, 0.35]] }).put('church', 1380, { deep: 0.72 }).put('home2', 2250, { deep: 0.9, glows: [[-250, -170, 170, 0.4], [270, -170, 170, 0.4]], smokes: [250, -800] }).put('well', 1500, { deep: 0.95 }).put('home1', 3500, { deep: 0.88, flip: true });
      b.bare.push([x - 200, x + 4300]);
      b.clear.push([x + 200, x + 3900]);
      const stand = x + 780;
      b.people.push({ kind: 'carollers', x: stand, flag: 'carol', lines: ['Bună seara! Mulțumim pentru sanie.', 'Vântul ne-a luat steaua, clopotul și toba. Fără ele nu putem colinda!', 'Ne ajutați să le găsim?'], done: ['Mulțumim! Să aveți o iarnă caldă, împreună!'] });
      b.targets.push({ takes: ['star', 'bell', 'drum'], count: 3, x: stand, flag: 'carol', ask: 'dă-le copiilor', shows: [['bell', -160, 4, 0.8], ['drum', 175, 10, 0.75], ['star', 30, -178, 1]] });
      b.spots.push({ kind: 'ledge', x: x + 1560, y: y - 165, half: 128 }, { kind: 'ledge', x: x + 1860, y: y - 330, half: 128 }, { kind: 'ledge', x: x + 2160, y: y - 495, half: 128 });
      b.items.push({ kind: 'bell', x: x + 1330, ask: 'ia clopotul', goal: 'carol' }, { kind: 'star', x: x + 2180, y: y - 495, ask: 'ia steaua', goal: 'carol' }, { kind: 'drum', x: x + 2800, y: y - 330, ask: 'ia toba', goal: 'carol' });
      b.blocks.push({ kind: 'woodpile', x: x + 2800, half: 126, high: 330, boost: true });
      b.goals.push({ flag: 'carol', x: stand, text: 'Clopotul e lângă fântână, steaua sus pe scânduri, iar toba pe stiva de lemne. Le dăm pe rând copiilor.' });
      b.hearts.push([x + 1560, 290, 2, 110, 0, 'red', y], [x + 1860, 455, 2, 110, 0, 'plum', y], [x + 2160, 640, 3, 150, 20, 'gold', y], [x + 2800, 480, 3, 150, 20, 'red', y], [x + 400, 110, 3, 220, 0, 'plum', y]);
      b.go(x + 1330, { y, take: 'bell' }).go(stand + 60, { y, give: 1 }).go(x + 1560, { y: y - 165, hop: true }).go(x + 1860, { y: y - 330, hop: true }).go(x + 2160, { y: y - 495, hop: true }).go(x + 2180, { y: y - 495, take: 'star' }).go(stand + 60, { y, give: 2, off: true });
      b.go(x + 2625, { y, act: 'boost' }).go(x + 2800, { y: y - 330, take: 'drum' }).go(stand + 60, { y, give: 3, off: true });
      mission(b, 'carolled', x + 420, stand);
      b.memory(1090, 'carollers', 'Seara în care am colindat', { needs: 'carol' });
      b.go(x + 1090, { y, wait: 'memory' }).go(x + 2625, { y, act: 'boost' });
      b.to(3300, 0);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'carolled' });
      b.go(b.x + 20, { until: 'carolled' });
      b.to(420, 0).passed();
      b.people.push({ kind: 'grandmother', x: b.x + 330, lines: ['Poftim câte un colac cald, dragii mei.', 'Cabana e după pădure. Aveți grijă, pârâul e înghețat doar pe margini.'] });
      b.to(700, 0).walk(600);
      b.say(40, ['he', 'Un bulgăre cât casa!'], ['she', 'Singur nu-l miști. Pun și eu umărul.']);
      b.tip(60, 420, 'push');
      b.ball();
      // A letter, for who looks up.
      b.ledges(2);
      b.finds.push({ kind: 'note', id: 'winter-hug', x: b.high.x, y: b.high.y, text: 'Dacă citești asta, înseamnă că ai privit și în sus, nu doar înainte. Când drumul e greu, oprește-te o clipă și ține pe cineva în brațe.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1000, 0).passed().walk(800);
    } },

    { id: 'cabin', name: 'Lumina din cabană', lead: 'she', last: true, make(b) {
      b.sky('night');
      b.woods(6400);
      b.say(-380, ['she', 'Ce liniște e în pădure…'], ['he', 'Dă-mi mâna. Mai avem puțin.']);
      b.tip(-300, 500, 'stroll');
      b.walk(1100);
      b.floes(3).walk(700);
      b.say(-40, ['he', 'Podul e ridicat. Cineva trebuie să țină roata.'], ['she', 'O țin eu. Tu treci și leagă-l de partea cealaltă!']);
      b.tip(60, 420, 'crank');
      b.draw();
      b.walk(700).gap(240).pile();
      const x = b.pin().x + 200, y = b.y;
      // The clearing: ice around the cabin, three bundles of wood, the hearth.
      b.to(3900, 0);
      b.bare.push([x - 200, b.x + 900]);
      b.clear.push([x + 1500, b.x + 300]);
      b.storms.push({ x0: x + 300, x1: b.x + 900, calm: 'lit' });
      b.talks.push({ x: x + 60, lines: [['he', 'Uite cabana! Dar e stinsă și prinsă toată în gheață.'], ['she', 'Atunci o încălzim noi.']] });
      b.spots.push({ kind: 'ledge', x: x + 760, y: y - 165, half: 128 });
      b.items.push({ kind: 'firewood', x: x + 420, ask: 'ia lemnele', goal: 'wood' }, { kind: 'firewood', x: x + 760, y: y - 165, ask: 'ia lemnele', goal: 'wood' }, { kind: 'firewood', x: x + 2050, ask: 'ia lemnele', goal: 'wood' });
      b.blocks.push({ kind: 'ice', x: x + 1420, half: 105, high: 450, opens: 'open1' });
      b.knots.push({ x: x + 1250, gesture: 'hug', flag: 'open1', time: 2.6, ask: 'ține: îmbrățișare' });
      const hearth = x + 2750;
      b.scenery.push({ name: 'cabin', x: x + 2300, deep: 0.94, smokes: undefined }, { name: 'cabin-light', x: x + 2300, deep: 0.94, needs: 'lit', shines: true, glows: [[-215, -230, 260, 0.5], [214, -230, 260, 0.5], [0, -200, 260, 0.4]], smokes: [190, -830] });
      b.targets.push({ takes: ['firewood'], count: 3, x: hearth, flag: 'wood', ask: 'pune lemnele', shows: [] });
      b.scenery.push({ name: 'firewood', x: hearth, needs: 'wood', gone: 'lit' }, { name: 'fire', x: hearth, needs: 'lit', shines: true, burns: true });
      b.scenery.push({ name: 'bench', x: hearth + 330, gone: 'home' });
      b.levers.push({ kind: 'none', x: hearth, flag: 'lit', time: 1.4, needs: 'wood', ask: 'ține: aprinde focul' });
      b.goals.push({ flag: 'open1', x: x + 1250, text: 'Gheața se topește doar dacă ne ținem în brațe.' }, { flag: 'wood', x: hearth, text: 'Trei legături de lemne: una pe potecă, una pe scânduri, una lângă cabană. Le ducem la vatră.' }, { flag: 'lit', x: hearth, text: 'Acum putem aprinde focul.' });
      b.hearts.push([x + 760, 290, 2, 110, 0, 'red', y], [x + 1900, 110, 4, 300, 0, 'plum', y], [x + 420, 250, 3, 200, 30, 'gold', y]);
      b.go(x + 1190, { y, hug: 'open1' }).go(x + 420, { y, take: 'firewood' }).go(hearth - 60, { y, give: 1 }).go(x + 760, { y: y - 165, hop: true, take: 'firewood' }).go(hearth - 60, { y, give: 2, off: true }).go(x + 2050, { y, take: 'firewood' }).go(hearth - 60, { y, give: 3 }).go(hearth - 40, { y, hold: 'lit' });
      mission(b, 'hearth', x + 300, hearth);
      b.finds.push({ kind: 'memory', id: 'cabin', x: x + 1950, text: 'Lumina din cabană', needs: 'lit' });
      b.go(x + 1950, { y, wait: 'memory' });
      b.seats.push({ x: hearth + 330, y, flag: 'home', needs: 'lit', ask: 'așezați-vă lângă foc', lines: [['she', 'Mi-a fost frig tot drumul.'], ['he', 'Și acum?'], ['she', 'Acum nu mai știu ce e frigul.']] });
      b.go(hearth + 300, { y, act: 'sit' });
      b.camera.push([x + 1200, 1080], [x + 1900, 1240], [hearth + 200, 1240], [hearth + 900, 1080]);
    } },
  ],
};
