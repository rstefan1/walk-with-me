// Loads pictures, keeps them while they are needed and gives them to the graphics card.
//
// There are three sets of the same pictures: `full`, `half` (a quarter of the memory, for weak devices) and `old`
// (as small as half, for browsers that cannot open .webp).
import { FILES } from '../../assets/places.js';

const WEBP = 'data:image/webp;base64,UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==';

function load(url, tries) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => {
      if (tries > 0) setTimeout(() => load(url, tries - 1).then(resolve, reject), 900);
      else reject(new Error('missing picture: ' + url));
    };
    image.src = url;
  });
}

/** Which set this device gets; `wish` is 'full', 'half', 'old' or nothing. */
export async function choose(gfx, wish) {
  if (wish === 'old') return 'old';
  const webp = await load(WEBP, 0).then(image => image.width === 1, () => false);
  if (!webp) return 'old';
  if (wish) return wish;
  const pixels = Math.max(screen.width, screen.height) * Math.min(window.devicePixelRatio || 1, 2);
  const weak = gfx.kind === '2d' || gfx.most < 4096 || (navigator.deviceMemory || 4) <= 2 || (navigator.hardwareConcurrency || 4) <= 2 || pixels <= 1000;
  return weak ? 'half' : 'full';
}

export class Library {
  constructor(gfx) {
    this.gfx = gfx;
    this.set = 'full';
    this.images = {};       // name: promise of a picture
    this.textures = {};
  }

  /** Another set from now on: nothing that is loaded is of use. */
  use(set) {
    this.set = set;
    this.images = {};
    for (const name of Object.keys(this.textures)) this.gfx.free(this.textures[name]);
    this.textures = {};
  }

  url(name) {
    return 'assets/' + this.set + '/' + name + (FILES[name][2] ? (this.set === 'old' ? '.png' : '.webp') : '.jpg');
  }

  /** Loads the pictures with these names; `told` hears how many of them are here. */
  fetch(names, told) {
    let ready = 0;
    return Promise.all(names.map(name => {
      if (!this.images[name]) {
        this.images[name] = load(this.url(name), 3);
        this.images[name].catch(() => { delete this.images[name]; });
      }
      return this.images[name].then(image => { ready++; if (told) told(ready / names.length); return image; });
    }));
  }

  /** The textures with these names. Everything else leaves the graphics card; `soon` stays loaded. */
  async open(names, soon) {
    const images = await this.fetch(names), found = {};
    for (const name of Object.keys(this.textures)) if (names.indexOf(name) < 0) { this.gfx.free(this.textures[name]); delete this.textures[name]; }
    for (const name of Object.keys(this.images)) if (names.indexOf(name) < 0 && soon.indexOf(name) < 0) delete this.images[name];
    names.forEach((name, k) => { found[name] = this.textures[name] = this.textures[name] || this.gfx.texture(images[k], FILES[name]); });
    return found;
  }
}
