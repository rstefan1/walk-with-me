<div align="center">

<img src="docs/title.jpg" alt="The first page of the game: he and she on the two banks of a river, under a wooden sign that says Hai cu mine" width="100%">

# Walk with Me

**A quiet browser game about two people and one road through the villages and hills of Bucovina.**

![JavaScript](https://img.shields.io/badge/JavaScript-ES_modules-f0c94a?style=flat-square&labelColor=2f4566)
![WebGL](https://img.shields.io/badge/WebGL-with_2D_fallback-c8403a?style=flat-square&labelColor=2f4566)
![Dependencies](https://img.shields.io/badge/runtime_dependencies-0-4a8f5a?style=flat-square&labelColor=2f4566)
![Build step](https://img.shields.io/badge/build_step-none-4a8f5a?style=flat-square&labelColor=2f4566)

[The game](#the-game) · [Chapters](#chapters) · [Quick start](#quick-start) · [Controls](#controls) · [How it works](#how-it-works) · [Tests](#tests) · [License](#license)

</div>

## The game

A girl and a boy notice each other across a river. Twelve chapters later they walk home as a family of four. You lead one of
them; the other follows, and helps where one alone cannot pass. What opens the way is tenderness: a hug melts the ice, a caress
calms the storm.

<p align="center">
  <img src="docs/hug.webp" alt="The two of them hug in a snowy forest, and the wall of ice in front of them melts" width="720">
  <br>
  <sub>Ice has closed the path. Hold <kbd>F</kbd>, and the hug melts it.</sub>
</p>

- **12 chapters, 36 boards**, about an hour of play, with seasons that change along the way
- **Missions on the road:** herd sheep, run a water mill, carry a wedding cake, dance a hora, play hide-and-seek with the children
- **Nothing can be lost:** whoever falls simply tries again, and whoever is stuck gets help
- **An album** that fills with a picture from every board
- **Keyboard or touch**, landscape or portrait, on old phones and laptops too
- **Private:** progress stays in the browser, and nothing is sent anywhere

The game itself is in Romanian, where it is called **Hai cu mine**.

<table>
  <tr>
    <td width="50%"><img src="docs/mill.jpg" alt="She lets the water run and a sack of grain floats along the channel to the mill"></td>
    <td width="50%"><img src="docs/wedding.jpg" alt="Bride and groom dance to a fiddle while hearts with arrows show the steps"></td>
  </tr>
  <tr>
    <td align="center"><sub>Bringing grain to the water mill</sub></td>
    <td align="center"><sub>Dancing the hora at the wedding</sub></td>
  </tr>
  <tr>
    <td><img src="docs/umbrella.jpg" alt="The two of them fly over a spring valley, holding on to one umbrella"></td>
    <td><img src="docs/family.jpg" alt="Parents and two children walk with a lantern under apple trees"></td>
  </tr>
  <tr>
    <td align="center"><sub>One umbrella, and a strong wind</sub></td>
    <td align="center"><sub>Four of them, on the way with a lantern</sub></td>
  </tr>
</table>

## Chapters

Each row goes once through the seasons. The first six chapters are how it happened; the other six are the future as the two of them dream of it.

<table>
  <tr><th width="25%">Spring</th><th width="25%">Summer</th><th width="25%">Autumn</th><th width="25%">Winter</th></tr>
  <tr>
    <td align="center" valign="top"><img src="assets/cards/1.jpg" alt="Chapter 1: Far apart"><br><b>1. Far apart</b><br><sub><i>Primăvara, departe</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/2.jpg" alt="Chapter 2: Closer"><br><b>2. Closer</b><br><sub><i>Vara, mai aproape</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/3.jpg" alt="Chapter 3: Hand in hand"><br><b>3. Hand in hand</b><br><sub><i>Toamna, de mână</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/4.jpg" alt="Chapter 4: The embrace"><br><b>4. The embrace</b><br><sub><i>Iarna, îmbrățișarea</i></sub></td>
  </tr>
  <tr>
    <td align="center" valign="top"><img src="assets/cards/5.jpg" alt="Chapter 5: A kiss on the cheek"><br><b>5. A kiss on the cheek</b><br><sub><i>Primăvara, sărutul pe obraz</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/6.jpg" alt="Chapter 6: The first kiss"><br><b>6. The first kiss</b><br><sub><i>Vara, primul sărut</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/7.jpg" alt="Chapter 7: The wedding"><br><b>7. The wedding</b><br><sub><i>Toamna, nunta</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/8.jpg" alt="Chapter 8: Their own house"><br><b>8. Their own house</b><br><sub><i>Iarna, casa lor</i></sub></td>
  </tr>
  <tr>
    <td align="center" valign="top"><img src="assets/cards/9.jpg" alt="Chapter 9: Three of them"><br><b>9. Three of them</b><br><sub><i>Primăvara, în trei</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/10.jpg" alt="Chapter 10: Four of them"><br><b>10. Four of them</b><br><sub><i>Vara, în patru</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/11.jpg" alt="Chapter 11: On foot"><br><b>11. On foot</b><br><sub><i>Toamna, pe jos</i></sub></td>
    <td align="center" valign="top"><img src="assets/cards/12.jpg" alt="Chapter 12: Home"><br><b>12. Home</b><br><sub><i>Iarna, acasă</i></sub></td>
  </tr>
</table>

## Quick start

There is nothing to install or build. You need Python 3 for the small local server, and a modern browser.

```bash
git clone https://github.com/rstefan1/walk-with-me.git
cd walk-with-me
python3 serve.py
```

Then open <http://localhost:8000>.

To play on a phone in the same Wi-Fi network, run `python3 serve.py 8000 0.0.0.0` and open `http://<address of your computer>:8000`
on it. To publish the game, put the folder on any static host.

## Controls

| Action | Keyboard | Touch |
|:--|:--|:--|
| Walk | <kbd>←</kbd> <kbd>→</kbd> or <kbd>A</kbd> <kbd>D</kbd> | arrows |
| Jump | <kbd>Space</kbd>, <kbd>↑</kbd> or <kbd>W</kbd> | jump button |
| Take, put, turn, help | <kbd>E</kbd> | hand button |
| Gesture | hold <kbd>F</kbd> | hold the heart |
| Walk hand in hand | hold <kbd>F</kbd> and an arrow | hold the heart and an arrow |

<p align="center">
  <img src="docs/phone.webp" alt="The same dance on a phone held upright and on its side, with touch buttons" width="720">
</p>

## How it works

Plain JavaScript modules, served as they are. The world knows nothing about the page: it moves on by small steps of time and
reports what happened, so a robot can play it without drawing a single picture.

```mermaid
flowchart LR
    boards["<b>boards</b><br>12 chapters, 36 boards"] --> world["<b>world</b><br>the couple, gestures, missions"]
    input["<b>input</b><br>keys and touch"] --> world
    world --> view["<b>view</b><br>scenery, figures, light"]
    view --> gfx["<b>gfx</b><br>WebGL or 2D canvas"]
    world -- what happened --> page["<b>main</b><br>the page and its clock"]
    page --> ui["<b>ui</b><br>words, hints, album"]
    page --> audio["<b>audio</b><br>music and sounds"]
    page --> save["<b>save</b><br>progress in the browser"]
```

- **The pictures are painted by code.** Every figure, tree and house comes from the Python programs in `tools/paint`.
- **The music is played live.** Songs and sounds are made by Web Audio; there are no sound files.
- **It adapts to the device.** Weak devices get smaller pictures, and when the game runs slowly it draws less until it is fast again.

| Folder | Contents |
|:--|:--|
| [`js/core`](js/core) | drawing, loading, input, saving, the pace of slow devices |
| [`js/board`](js/board) | the world: the couple, the children, gestures, obstacles, missions, and how they are drawn |
| [`js/boards`](js/boards) | the 12 chapters, three boards each, written with [`builder.js`](js/board/builder.js) |
| [`js/audio`](js/audio) | songs and sounds |
| [`js/ui`](js/ui) | speech bubbles, hints, the album |
| [`assets`](assets) | the pictures: full size, half size, and PNG for browsers without WebP |
| [`tools/paint`](tools/paint) | the programs that paint the pictures |
| [`tests`](tests) | the robot and the other checks |

### Working on it

These can be added to the address, for example `http://localhost:8000/?board=7&set=half`:

| Parameter | Effect |
|:--|:--|
| `board=7` | starts at a board (0–35) and leaves the saved progress alone |
| `x=3000` | together with `board`, starts further along the road |
| `set=half` | uses the small pictures that weak devices get |
| `plain` | draws without WebGL |

To paint the pictures again:

```bash
pip install numpy opencv-python Pillow
python3 tools/paint/build.py            # everything
python3 tools/paint/build.py things     # only sheets with this in the name
python3 tools/paint/build.py cards      # the chapter pictures
```

## Tests

A robot plays every board from beginning to end. Other checks look at the words, the controls, the drawing and the sound, in a
real browser.

```bash
pip install playwright
playwright install chromium
python3 tests/robot.py          # all boards
python3 tests/robot.py 0 1 2    # only these
```

<details>
<summary><b>All checks</b></summary>
<br>

| Command | What it checks |
|:--|:--|
| `python3 tests/robot.py` | every board can be played to its end |
| `python3 tests/tasks.py` | missions that are played badly still come to an end |
| `python3 tests/guide.py` | the arrow knows the next place in every mission, and hangs over every wheel, sled and last place |
| `python3 tests/keys.py` | the keys for things and for gestures, also with full arms |
| `python3 tests/touch.py` | walking, jumping and gestures by touch; every sound and song |
| `python3 tests/hands.py` | walking hand in hand, with the children too |
| `python3 tests/covers.py 844x390` | words do not lie over the couple or over each other |
| `python3 tests/steady.py 844x390` | words stay in place and do not jump about |
| `python3 tests/songs.py` | the tunes fit their chords, and no two are alike |
| `python3 tests/ground.py` | the ground has no holes, with WebGL and without |
| `python3 tests/pace.py` | the picture gets lighter on slow devices, and sharp again |
| `python3 tests/speed.py` | how heavy the boards are: time, textures, downloads |
| `python3 tests/flow.py <folder>` | first page, going on, new game, the ending; saves pictures |
| `python3 tests/album.py <folder>` | every page of the album fits, turns and closes; saves pictures |

</details>

## License

© 2026 Robert Ștefan. The code and the content of the game have different licenses:

| Part | License |
|:--|:--|
| **Code:** everything that is not listed below | [MIT](LICENSE) |
| **Content:** the story and all texts of the game, the songs in `js/audio/songs.js`, the pictures in `assets` and `docs`, and the programs in `tools/paint` that paint them | [CC BY-NC-SA 4.0](assets/LICENSE) |
| **Font:** [Baloo 2](https://github.com/EkType/Baloo2) by its project authors, in `assets/fonts` | [SIL OFL 1.1](assets/fonts/OFL.txt) |

The content may be shared and adapted with credit, not for commercial purposes, and under the same license. The texts are content
also where they stand inside code files, as in `js/boards`.
