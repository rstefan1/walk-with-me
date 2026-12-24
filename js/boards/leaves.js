// Chapter 11, autumn: all four of them walk. The children come along by themselves; hand in hand they are a row of four.

export default {
  id: 'autumn-four', number: 11, season: 'autumn', name: 'Toamna, pe jos', song: 'leaves', gesture: 'family', holds: true, shows: 'family', dream: true, kids: ['girl', 'boy'], wears: { pair: 'pair-four-autumn' }, sheets: ['things-hill'],
  learns: 'family', end: ['Drumul care se face într-o oră l-au făcut într-o zi. A fost cea mai bună zi.', 'Se lasă iarna. E vremea colindelor.'],
  boards: [
    { id: 'leaves', name: 'Frunzele', lead: 'he', make(b) {
      b.put('home2', -160, { deep: 0.9 });
      b.bare.push([-600, 500]);
      b.say(-400, ['boy', 'Merg! Merg! Merg!'], ['he', 'Mergi, campionule.'], ['girl', 'L-am învățat eu.']);
      b.tip(-200, 700, 'four');
      b.walk(1100).gap(210).walk(700);
      b.bushes('gathered', 'Copiii s-au ascuns. Căutați tufa care se mișcă și chicotește.', [[1, 4], [5, 0]]);
      const { x } = b.tasks[0];
      b.talks.push({ x: x - 400, lines: [['girl', 'Hai de-a v-ați ascunselea! Voi numărați.'], ['boy', 'Eu scund!']] });
      b.tips.push({ x0: x + 160, x1: x + 2600, text: 'hide', gone: 'gathered' });
      b.quest('treasure', x - 300);
      b.shut('treasure');
      b.storms.push({ x0: b.x - 100, x1: b.x + 1500, kind: 'leaves', calm: 'still' });
      b.say(80, ['girl', 'Ne ia vântul!'], ['she', 'Toți lângă mine. Strâns, strâns!']);
      b.tip(100, 520, 'family', { gone: 'still' });
      b.charm('whirl', 'family', 'still', 'îmbrățișare în patru');
      b.after('still', -300, ['boy', 'Gata vântul.'], ['she', 'Gata. Nu ne-a găsit loc printre noi.']);
      b.photo(380, 'leaves', 'Toți patru');
      b.walk(600).ball();
      b.walk(900);
    } },

    { id: 'kite', name: 'Zmeul', lead: 'she', make(b) {
      b.put('hay', 700).put('wagon', 330);
      b.say(-400, ['boy', 'Sus! Sus!'], ['she', 'Ce e sus?'], ['girl', 'Vrea un zmeu. Eu îl înțeleg.']);
      b.walk(1000).floes(3).walk(700);
      b.errand({ flag: 'built', ask: 'leagă zmeul', text: 'Zmeul e pe drum, coada lui pe scânduri, iar sfoara sus, pe stâncă.', shows: [['tail', 150, 6, 1], ['spool', 250, 6, 1]],
        things: [{ kind: 'kite', how: 'ground', ask: 'ia zmeul' }, { kind: 'tail', how: 'ledges', ask: 'ia coada' }, { kind: 'spool', how: 'pile', ask: 'ia sfoara' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'spool', x: x + 20, needs: 'built', shines: true, flies: 'kite' });
      b.quest('flying', x - 300);
      b.shut('flying');
      b.after('flying', -400, ['girl', 'Zboară! Tati, zboară!'], ['he', 'Dă-i sfoară. Știe el drumul înapoi.']);
      b.photo(300, 'kite', 'Zmeul nostru');
      b.walk(600).span(900).walk(500);
      b.letter('autumn-four', 'Într-o zi o să mergi mai încet și ei mai repede. Dacă azi îi aștepți tu, atunci o să te aștepte ei.');
      b.charm('whirl', 'family', 'quiet', 'îmbrățișare în patru');
      b.draw().walk(900);
    } },

    { id: 'picnic', name: 'Dealul', lead: 'he', last: true, make(b) {
      b.sky('evening');
      b.woods(1200);
      b.say(-400, ['girl', 'Mai e mult?'], ['he', 'Doar un deal.'], ['girl', 'Așa ai zis și la dealul celălalt.']);
      b.walk(1000).gap(220).walk(600);
      b.say(40, ['boy', 'Mâna!'], ['she', 'Uite mâna mea. Și pe a ei.']);
      const from = b.x, lamp = dx => b.lamp(dx, 'path', 'aprinde felinarul', 'A rămas un felinar stins pe potecă.');
      lamp(200);
      b.to(420, 0).span(900);
      lamp(200);
      b.to(420, 0).pile();
      lamp(160);
      b.to(440, 0).passed();
      b.quest('up', from);
      b.shut('up');
      b.walk(500).charm('whirl', 'family', 'calm', 'îmbrățișare în patru');
      b.walk(700).floes(2).walk(600).to(500, -120);
      b.photo(260, 'hill', 'De aici se vede tot drumul');
      b.put('cloth', 1010).put('appletree', 1300, { deep: 0.95 });
      b.rest(620, 'family', 'opriți-vă pe deal', [['she', 'De aici se vede tot drumul.'], ['he', 'Și moara, și puntea, și școala.'], ['girl', 'Ați mers mult.'], ['she', 'Am avut cu cine.']]);
    } },
  ],
};
