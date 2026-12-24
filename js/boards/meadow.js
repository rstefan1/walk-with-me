// Chapter 2, summer: they walk on the same road now, a few steps apart, and every board brings them nearer. A red rose.

export default {
  id: 'summer-rose', number: 2, season: 'summer', name: 'Vara, mai aproape', song: 'summer', gesture: 'rose', shows: 'hands',
  learns: 'rose', end: ['Vara, pașii dintre ei s-au făcut tot mai puțini, iar ea a primit un trandafir roșu.', 'Toamna coc merele, și drumul trece peste o punte.'],
  boards: [
    { id: 'hay', name: 'La fân', lead: 'she', gap: 300, make(b) {
      b.put('home2', -200, { deep: 0.9 }).put('hay', 900, { deep: 0.94, scale: 0.9 }).put('hay', 1500, { deep: 0.9, scale: 0.8 });
      b.bare.push([-600, 1800]);
      b.say(-400, ['he', 'Ai venit!'], ['she', 'Am zis că vin. De ce mergi așa departe?'], ['he', 'Nu voiam să te grăbesc.']);
      b.walk(1000).walk(700);
      b.say(-60, ['she', 'Căpița asta e cât casa!'], ['he', 'Te ridic eu.']);
      b.pile().floes(2);
      b.say(120, ['he', 'Carul stă în drum. Pleacă abia când e plin.'], ['she', 'Trei snopi și e gata!']);
      b.errand({ flag: 'loaded', ask: 'pune snopul în car', text: 'Un snop e pe pajiște, unul pe scânduri și unul sus, pe căpiță. Îi ducem la car.', show: { name: 'wagon' }, shows: [['sheaf', -90, -70, 1.1], ['sheaf', 10, -78, 1.1], ['sheaf', 100, -70, 1.1]],
        things: [{ kind: 'sheaf', how: 'ground', ask: 'ia snopul' }, { kind: 'sheaf', how: 'ledges', ask: 'ia snopul' }, { kind: 'sheaf', how: 'pile', ask: 'ia snopul' }] });
      b.quest('harvest', b.targets[0].x - 300);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'harvest' });
      b.go(b.x + 20, { until: 'harvest' }).to(420, 0).passed();
      b.memory(300, 'first-hay', 'Prima zi la fân').put('hay', 120, { deep: 0.96 }).walk(900);
      b.gap(230).walk(900);
    } },

    { id: 'sheepfold', name: 'La stână', lead: 'he', gap: 240, make(b) {
      b.woods(900);
      b.say(-380, ['she', 'Azi mergi mai aproape.'], ['he', 'Să nu te pierd pe munte.']);
      b.walk(900).floes(3).walk(600).gap(230);
      b.put('cabin', 700, { deep: 0.92 });
      b.herd('home-sheep', 'Oile fug de voi. Treceți pe lângă ele și mergeți în spatele lor, spre stână. Una doarme: trebuie trezită.', { picture: 'sheep', scale: 0.8 });
      const home = b.tasks[0].x;
      b.people.push({ kind: 'shepherd', x: home, flag: 'home-sheep', lines: ['Bună ziua! Mi s-au împrăștiat oile!', 'Nu le chemați, că fug. Mergeți în spatele lor și vin singure acasă.'], done: ['Bravo! Mergeți sănătoși, și aveți grijă unul de altul!'] });
      b.tips.push({ x0: home + 60, x1: home + 1400, text: 'herd', gone: 'home-sheep' });
      b.quest('shepherd', home - 300);
      b.blocks.push({ kind: 'gate', after: 'gate-open', x: b.x + 160, half: 60, high: 470, opens: 'shepherd' });
      b.go(b.x + 20, { until: 'shepherd' }).to(420, 0).passed();
      b.memory(300, 'lambs', 'Toate oile, acasă').walk(900);
      b.say(-100, ['he', 'Podul e ridicat. Ții tu roata, sau eu?'], ['she', 'Ține-o tu. Eu trec și îl leg.']);
      b.draw();
      b.ledges(2);
      b.finds.push({ kind: 'note', id: 'summer-rose', x: b.high.x, y: b.high.y, text: 'Nu trebuie să ajungi primul. Trebuie doar să fie cineva cu care să te oprești la umbră.' });
      b.go(b.high.x, { y: b.high.y, wait: 'note' });
      b.to(1050, 0).passed().walk(900);
    } },

    { id: 'rose', name: 'Trandafirul', lead: 'she', gap: 180, last: true, make(b) {
      b.sky('evening');
      b.say(-380, ['she', 'Se face seară. Mai avem mult?'], ['he', 'Mai avem. Dar parcă nu mă grăbesc.']);
      b.walk(900).pile().floes(2);
      b.say(60, ['she', 'Uite, un trandafir uscat. Săracul de el…'], ['he', 'Îi e sete. Sunt găleți cu apă pe aici.']);
      const x = b.x + 420;
      b.errand({ flag: 'watered', ask: 'udă trandafirul', text: 'Trandafirul are nevoie de trei găleți cu apă: una e aproape, una pe scânduri, una dincolo de pârâu.', show: { name: 'rosebush-dry', gone: 'watered' }, shows: [],
        things: [{ kind: 'bucket', how: 'ground', ask: 'ia găleata' }, { kind: 'bucket', how: 'ledges', ask: 'ia găleata' }, { kind: 'bucket', how: 'brook', ask: 'ia găleata' }] });
      b.scenery.push({ name: 'rosebush', x, needs: 'watered', shines: true });
      b.quest('bloomed', x - 300);
      b.after('watered', x - 420 - b.x, ['he', 'A înflorit! Unul dintre ei e pentru tine.'], ['she', 'Un trandafir roșu…']);
      b.walk(600);
      b.say(40, ['she', 'Mărăcini până la cer. Pe aici nu trece nimeni.'], ['he', 'Am eu ceva ce s-ar putea să-i îmblânzească.']);
      b.tip(60, 420, 'rose', { gone: 'arbour' });
      b.charm('brambles', 'rose', 'arbour', 'trandafirul', { after: 'arbour' });
      b.memory(200, 'red-rose', 'Trandafirul roșu').walk(800);
      b.go(b.x - 600, { wait: 'memory' });
      b.put('rosebush', 330, { scale: 0.9 }).put('rosebush', 720, { scale: 1.05, flip: true });
      b.rest(520, 'rose', 'opriți-vă aici', [['she', 'Îl păstrez.'], ['he', 'E doar un trandafir.'], ['she', 'Nu e doar un trandafir.']]);
    } },
  ],
};
