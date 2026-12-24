// Arrows, Space, E for things and F for each other on a keyboard; two arrows, a jump button, a hand and a heart on a touch screen.
const LEFT = ['ArrowLeft', 'KeyA'], RIGHT = ['ArrowRight', 'KeyD'], JUMP = ['Space', 'ArrowUp', 'KeyW'], ACT = ['KeyE', 'Enter', 'ArrowDown', 'KeyS'], LOVE = ['KeyF', 'KeyQ'];
const ALL = LEFT.concat(RIGHT, JUMP, ACT, LOVE);

export class Input {
  constructor(pad, jump, act, love) {
    this.keys = {};
    this.touch = { way: 0, jump: false, act: false, love: false };
    this.pressed = false;     // a jump asked for since the last step
    this.acted = false;       // the same for the action
    this.pad = pad;
    this.jumpButton = jump;
    this.actButton = act;
    this.loveButton = love;
    this.enabled = false;
    addEventListener('keydown', event => {
      if (!this.enabled || ALL.indexOf(event.code) < 0) return;
      event.preventDefault();
      if (!event.repeat && JUMP.indexOf(event.code) >= 0) this.pressed = true;
      if (!event.repeat && ACT.indexOf(event.code) >= 0) this.acted = true;
      this.keys[event.code] = true;
    });
    addEventListener('keyup', event => { this.keys[event.code] = false; });
    addEventListener('blur', () => this.release());
    const follow = event => this.fingers(event);
    for (const area of [pad, jump, act, love]) {
      for (const kind of ['touchstart', 'touchmove', 'touchend', 'touchcancel']) area.addEventListener(kind, follow, { passive: false });
    }
  }

  side(x) {
    const box = this.pad.getBoundingClientRect();
    return x < box.left + box.width / 2 ? -1 : 1;
  }

  fingers(event) {
    event.preventDefault();
    let way = 0, jump = false, act = false, love = false;
    for (const finger of Array.from(event.touches)) {
      if (this.pad.contains(finger.target)) way = this.side(finger.clientX);
      if (this.jumpButton.contains(finger.target)) jump = true;
      if (this.actButton.contains(finger.target)) act = true;
      if (this.loveButton.contains(finger.target)) love = true;
    }
    if (jump && !this.touch.jump) this.pressed = true;
    if (act && !this.touch.act) this.acted = true;
    this.touch = { way, jump, act, love };
    this.show();
  }

  release() {
    this.keys = {};
    this.touch = { way: 0, jump: false, act: false, love: false };
    this.pressed = this.acted = false;
    this.show();
  }

  /** The buttons look pressed while they are. */
  show() {
    const { way, jump, act, love } = this.touch;
    this.pad.setAttribute('data-way', way);
    this.jumpButton.classList.toggle('held', jump);
    this.actButton.classList.toggle('held', act);
    this.loveButton.classList.toggle('held', love);
  }

  any(list) {
    return list.some(code => this.keys[code]);
  }

  /** What is asked for now. */
  read() {
    const { pressed, acted } = this;
    this.pressed = this.acted = false;
    if (!this.enabled) return { way: 0, jump: false, pressed: false, act: false, acted: false, love: false };
    const way = (this.any(RIGHT) ? 1 : 0) - (this.any(LEFT) ? 1 : 0) || this.touch.way;
    return { way, jump: this.any(JUMP) || this.touch.jump, pressed, act: this.any(ACT) || this.touch.act, acted, love: this.any(LOVE) || this.touch.love };
  }
}
