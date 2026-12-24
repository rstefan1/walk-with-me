"""The tunes: do their notes fit their chords, are no two of them alike, and are they equally loud? python3 tests/songs.py [name ...]
Two tunes are alike when they share turns of five notes, whatever key they are in; names given are also rendered and measured."""
import sys

from playwright.sync_api import sync_playwright

from browser import chromium
from shots import serve

READ = '''async () => {
  const { SONGS } = await import('/js/audio/songs.js'), { BOARDS } = await import('/js/boards/index.js'), out = {};
  for (const name of Object.keys(SONGS)) {
    const { pace, bar, key, parts } = SONGS[name], bad = [];
    let beat = 0, steps = 0;
    const deaf = new Proxy({}, { get: (_, what) => what === 'music' || what === 'effects' ? {} : (...words) => words.forEach(word => { if (word === undefined || (typeof word === 'number' && !isFinite(word))) bad.push(what + ' at ' + beat); }) });
    try { for (; beat < 900; beat++) SONGS[name].step(deaf, beat, 1); } catch (error) { bad.push(error.message + ' at ' + beat); }
    out[name] = { pace, bar, key, bad: bad.slice(0, 3), parts: Object.keys(parts).map(letter => parts[letter]) };
  }
  return out;
}'''
RENDER = '''async ([name, long]) => {
  const { SONGS } = await import('/js/audio/songs.js'), { Audio } = await import('/js/audio/audio.js'), song = SONGS[name], rate = 22050;
  const context = new OfflineAudioContext(1, rate * long, rate), audio = new Audio(), was = window.AudioContext;
  window.AudioContext = function () { return context; };
  context.resume = () => Promise.resolve();
  audio.wake();
  window.AudioContext = was;
  for (let beat = 0; beat * song.pace < long - 1; beat++) song.step(audio, beat, 0.1 + beat * song.pace);
  const data = (await context.startRendering()).getChannelData(0);
  let sum = 0, peak = 0;
  for (let k = 0; k < data.length; k++) { sum += data[k] * data[k]; peak = Math.max(peak, Math.abs(data[k])); }
  return [Math.sqrt(sum / data.length), peak];
}'''


def turns(song):
    """Every five notes in a row: the steps between them, and whether each is longer or shorter than the one before."""
    found = set()
    for part in song['parts']:
        line = [note for note in part['tune'] if note and note[0]]
        for k in range(len(line) - 4):
            run = line[k:k + 5]
            found.add(tuple((b[0] - a[0], (b[1] > a[1]) - (b[1] < a[1])) for a, b in zip(run, run[1:])))
    return found


if __name__ == '__main__':
    failed = False
    with sync_playwright() as play:
        browser = chromium(play)
        page = browser.new_page()
        page.goto(serve() + 'tests/robot.html')
        songs = page.evaluate(READ)
        for name, song in songs.items():
            fits = whole = strong = beats = 0
            for part in song['parts']:
                for k, note in enumerate(part['tune']):
                    if not note or not note[0]:
                        continue
                    chord = [tone % 12 for tone in part['chords'][k // song['bar'] % len(part['chords'])]]
                    whole += note[1]
                    fits += note[1] * (note[0] % 12 in chord)
                    if k % song['bar'] == 0:
                        beats += 1
                        strong += note[0] % 12 in chord
            line = '%-10s bar of %2d, %.2f s a step, key %+d: %3d%% of the notes in the chord, %d of %d first beats' % (name, song['bar'], song['pace'], song['key'], 100 * fits / whole, strong, beats)
            if song['bad'] or fits / whole < .68 or strong / beats < .8:
                failed = True
                line += '  ! ' + ', '.join(song['bad'] or ['out of tune'])
            print(line)
        names = list(songs)
        for k, one in enumerate(names):
            for other in names[k + 1:]:
                a, b = turns(songs[one]), turns(songs[other])
                same = len(a & b) / min(len(a), len(b))
                if same > .12 and {one, other} != {'spring', 'home'}:       # the theme of the two, at the beginning and at the end
                    failed = True
                    print('  ! alike:', one, other, '%d%%' % (100 * same))
        for name in sys.argv[1:]:
            loud, peak = page.evaluate(RENDER, [name, 24])
            wrong = not .018 < loud < .045 or peak > .98
            failed = failed or wrong
            print('%-10s loud %.3f, peak %.2f%s' % (name, loud, peak, '  ! too loud or too quiet' if wrong else ''))
        browser.close()
    sys.exit(failed)
