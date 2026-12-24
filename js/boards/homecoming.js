// Chapter 12, winter: all four carol through the village, dress a tree and go home. On the last road every gesture lights a lantern.

const LIT = [[-250, -170, 170, 0.45], [270, -170, 170, 0.45]];

export default {
  id: 'winter-four', number: 12, season: 'winter', name: 'Iarna, acasă', song: 'snowlight', gesture: 'family', holds: true, shows: 'family', dream: true, kids: ['girl', 'boy'], wears: { pair: 'pair-four-winter' }, sheets: ['things-home'],
  learns: 'all', end: ['Au deschis ochii. Erau tot pe deal, sub stele, și încă se țineau de mână.', '„Mergem?” „Mergem.” De aici, drumul e al vostru.'],
  boards: [
    { id: 'caroling', name: 'Colindul nostru', lead: 'she', song: 'carol', make(b) {
      b.sky('evening');
      b.say(-400, ['girl', 'Știu tot colindul. El știe doar sfârșitul.'], ['boy', '…și la aaanul!'], ['he', 'E de ajuns.']);
      b.walk(1000).gap(220);
      const from = b.x;
      const house = (name, dx, flag, answer) => {
        b.scenery.push({ name, x: b.x + dx, deep: 0.93, glows: [[-250, -170, 170, 0.3]] }, { name, x: b.x + dx, deep: 0.93, needs: flag, shines: true, glows: LIT, smokes: [250, -800] });
        b.levers.push({ kind: 'none', x: b.x + dx + 90, flag, time: 2, ask: 'ține: colindați' });
        b.goals.push({ flag, x: b.x + dx + 90, text: 'Mai e o casă la care n-am colindat.' });
        b.bare.push([b.x + dx - 700, b.x + dx + 700]);
        b.clear.push([b.x + dx - 500, b.x + dx + 500]);
        b.go(b.x + dx + 60, { hold: flag }).to(dx + 620, 0).passed();
        b.after(flag, -540, ...answer);
      };
      house('home1', 560, 'first', [['girl', 'Ne-au dat covrigi!'], ['boy', 'Doi!']]);
      b.gap(230).walk(500);
      house('home2', 560, 'second', [['she', 'Ai uitat strofa a doua.'], ['he', 'Am cântat-o în gând.']]);
      b.pile();
      house('home1', 560, 'third', [['girl', 'La casa asta ați colindat și voi?'], ['she', 'Odată, demult. Cu o stea și o tobă.']]);
      b.quest('caroled', from);
      b.shut('caroled');
      b.people.push({ kind: 'grandmother', x: b.x + 330, lines: ['Colindători mai frumoși n-am avut!', 'Poftim nuci și mere. Și câte un pupic fiecare.'] });
      b.photo(620, 'caroling', 'Colindătorii noștri');
      b.walk(600).floes(3);
      b.ball();
      b.walk(800);
    } },

    { id: 'tree', name: 'Bradul', lead: 'he', make(b) {
      b.sky('evening');
      b.woods(2200);
      b.say(-400, ['girl', 'Pe ăsta! Ba nu, pe ăsta!'], ['he', 'Nu-l tăiem. Îl împodobim aici, în pădure.'], ['boy', 'Și veverița?'], ['he', 'O să creadă că e ziua ei.']);
      b.walk(1000).floes(2).walk(700).pile();
      b.errand({ flag: 'dressed', ask: 'pune în brad', text: 'Globul e pe potecă, beteala pe scânduri, iar steaua sus, pe lemne.', shows: [['bauble', -90, -130, 0.8], ['garland', 60, -210, 1], ['star', 0, -540, 0.6]],
        things: [{ kind: 'bauble', how: 'ground', ask: 'ia globul' }, { kind: 'garland', how: 'ledges', ask: 'ia beteala' }, { kind: 'star', how: 'pile', ask: 'ia steaua' }] });
      const x = b.targets[0].x;
      b.scenery.push({ name: 'fir', x, deep: 0.98, gone: 'dressed' }, { name: 'fir-dressed', x, deep: 0.98, needs: 'dressed', shines: true, glows: [[0, -330, 520, 0.6]] });
      b.quest('shining', x - 300);
      b.shut('shining');
      b.after('shining', -380, ['boy', 'Uaaa…'], ['girl', 'Se vede din toată pădurea!']);
      b.storms.push({ x0: b.x - 100, x1: b.x + 2300, calm: 'sheltered' });
      b.say(80, ['she', 'Vine viscolul. Toți la mijloc!']);
      b.walk(400).charm('drift', 'family', 'sheltered', 'îmbrățișare în patru', { half: 150, high: 430 });
      b.photo(380, 'tree', 'Nici viscolul nu încape');
      b.letter('winter-four', 'Dacă ai ajuns până aici, ai mers mult. Uită-te lângă tine: cine e acolo, acela e „acasă”.');
      b.walk(500).draw().walk(800);
    } },

    { id: 'home', name: 'Acasă', lead: 'she', last: true, song: 'home', sheets: ['pair-final'], make(b) {
      b.sky('night');
      b.say(-400, ['girl', 'De ce sunt stinse toate felinarele?'], ['she', 'Se aprind altfel. Vă arătăm noi.']);
      b.walk(900);
      const from = b.x - 200, dark = 'Felinarul acesta se aprinde numai cu un gest.';
      b.put('home1', 700, { deep: 0.88, glows: LIT }).put('home2', 3050, { deep: 0.86, glows: LIT });
      b.glow(420, 'wave', 'g1', 'fă-i cu mâna', dark);
      b.after('g1', -120, ['he', 'Așa ne-am cunoscut. Peste râu.']);
      b.glow(420, 'rose', 'g2', 'trandafirul', dark);
      b.after('g2', -120, ['she', 'Un trandafir roșu, la fiecare drum.']);
      b.glow(420, 'hands', 'g3', 'de mână', dark);
      b.gap(230);
      b.glow(420, 'hug', 'g4', 'îmbrățișare', dark);
      b.after('g4', -120, ['he', 'Era viscol. Ți-era frig.']);
      b.glow(420, 'cheek', 'g5', 'sărut pe obraz', dark);
      b.floes(2);
      b.put('church', 900, { deep: 0.76 });
      b.glow(420, 'kiss', 'g6', 'sărut', dark);
      b.after('g6', -120, ['girl', 'Bleah!'], ['she', 'Atunci au coborât stelele.']);
      b.glow(420, 'dance', 'g7', 'dansați', dark);
      b.glow(420, 'caress', 'g8', 'mângâiere', dark);
      b.gap(230);
      b.glow(420, 'forehead', 'g9', 'sărut pe frunte', dark);
      b.after('g9', -120, ['he', 'Și ceața s-a ridicat.']);
      b.glow(420, 'family', 'g10', 'îmbrățișare în patru', dark);
      b.quest('road-home', from);
      b.shut('road-home');
      b.after('road-home', 40, ['girl', 'Acum se vede drumul!'], ['boy', 'Acasă!']);
      b.walk(900);
      b.pin().to(1700, 0);
      const home = b.x - 750;
      b.bare.push([home - 900, home + 1000]);
      b.clear.push([home - 800, home + 900]);
      b.scenery.push({ name: 'room', x: home, shines: true, glows: [[-380, -60, 300, 0.5], [190, -470, 320, 0.45]] }, { name: 'fir-dressed', x: home + 440, shines: true, scale: 0.62, glows: [[0, -200, 260, 0.5]] });
      b.finds.push({ kind: 'memory', id: 'home', x: home - 130, text: 'Acasă' });
      b.go(home - 130, { wait: 'memory' });
      b.camera.push([home - 900, 1080], [home - 300, 1160], [home + 900, 1160]);
      b.seats.push({ x: home + 90, y: b.y, pair: 'evening', flag: 'home', ask: 'stați lângă sobă', lines: [['girl', 'Mergem și mâine?'], ['he', 'Mergem.'], ['boy', 'Unde?'], ['she', 'Oriunde. Numai împreună.']] });
      b.go(home + 60, { act: 'sit' });
    } },
  ],
};
