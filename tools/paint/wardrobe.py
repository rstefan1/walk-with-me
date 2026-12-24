"""Who they are and what they wear. Plum is her colour and teal is his: they stand out from every season."""
from figure import SKIN

PLUM = ('#33163f', '#5b2b6b', '#8a4a99', '#b77cc3', '#e3bde6')
TEAL = ('#0d3440', '#17586a', '#2b8294', '#63b3bb', '#b5e0dd')
NAVY = ('#101d33', '#1d3454', '#345579', '#6488ab', '#aac6dc')
OCHRE = ('#6b3a0c', '#a8661a', '#dc9a34', '#f4c767', '#ffecb6')
CREAM = ('#a08c70', '#cdb798', '#eaddc4', '#faf3e3', '#fffdf7')
LINEN = ('#5d4b36', '#8a7253', '#b59c78', '#d9c5a2', '#f3e7cc')
WHITE = ('#8f9ab0', '#c3cad8', '#eceef3', '#fbfbfd', '#ffffff')
LEATHER = ('#2e1a10', '#57341e', '#875532', '#b98554', '#e2b98a')
DARK = ('#17151c', '#2c2a35', '#474554', '#6d6b7c', '#a2a0b0')
BROWN = ('#2c1c14', '#4d3425', '#73523b', '#9d785a', '#cbab8b')
RED = ('#4a0f14', '#8c1f22', '#c23a30', '#e96a4c', '#ffb08c')
CORAL = ('#7a241f', '#b8443a', '#e4705c', '#f7a48c', '#ffd8c6')
SKY = ('#1d3f6e', '#33669f', '#5b94cb', '#97c1e6', '#d7ebf8')
FUR = ('#a99a86', '#d2c6b3', '#efe8da', '#fdfaf3', '#ffffff')
FELT = ('#1c1512', '#37291f', '#584433', '#80664d', '#a58a6c')

DARK_HAIR = ('#120b0a', '#271815', '#432b24', '#6b483a', '#9b7058')
BROWN_HAIR = ('#2a160b', '#4c2b16', '#744627', '#a06a3f', '#cf9a68')

THREAD = ('#b3222a', '#2b1d20')

SHE = dict(thigh=78, shin=80, back=102, wide=60, waist=.66, arm=53, fore=50, limb=19, leg=25, palm=.80, neck=12, head=43, sole=.92, style='long', hair=DARK_HAIR, lashes=True, lips='#c4474a', iris='#5a3018')
HE = dict(thigh=85, shin=87, back=112, wide=74, waist=.84, arm=60, fore=55, limb=23, leg=29, palm=.94, neck=13, head=44, sole=1.06, style='short', hair=BROWN_HAIR, lips='#a8543f', iris='#3c4a2c')
GIRL = dict(thigh=43, shin=43, back=70, wide=43, waist=.76, arm=35, fore=31, limb=16, leg=20, palm=.62, neck=5, head=39, sole=.72, style='tails', hair=DARK_HAIR, lashes=True, lips='#c4474a', iris='#5a3018', child=1)
BOY = dict(thigh=33, shin=33, back=60, wide=42, waist=.86, arm=30, fore=27, limb=16, leg=20, palm=.58, neck=3, head=38, sole=.68, style='mop', hair=BROWN_HAIR, lips='#b0584a', iris='#3c4a2c', child=1)

HER = {
    'light': dict(top=CREAM, stitch=THREAD, sleeve=1.22, rolled=.42, wrist=RED, skirt=PLUM, long=1.32, pad=30, belt=RED, beads='#b3222a', legs=SKIN, shoes=LEATHER,
                  hems=((.95, '#f3c961', 3.4), (.90, '#fbf3e0', 2.2), (.85, '#f3c961', 1.8))),
    'spring': dict(top=PLUM, open=CREAM, collar=CREAM, skirt=CREAM, long=1.30, pad=28, legs=CREAM, shoes=RED, buttons='#f3c961', hems=((.94, '#b3222a', 3.2), (.89, '#8a4a99', 2.2), (.84, '#b3222a', 1.6))),
    'autumn': dict(top=PLUM, open=CREAM, collar=CREAM, skirt=OCHRE, long=1.36, pad=29, legs=DARK, boots=LEATHER, boot=42, buttons='#f3c961', hems=((.93, '#8c4a14', 2.6), (.87, '#fff0c8', 1.8))),
    'winter': dict(top=PLUM, coat=1.12, pad=22, fur=FUR, cuff=FUR, belt=DARK, legs=DARK, boots=LEATHER, boot=40, buttons='#f3c961', hat='wool', felt=CREAM, ball=FUR, scarf=CREAM, gloves=CREAM),
    'wedding': dict(top=WHITE, stitch=('#b3222a', '#c9962e'), sleeve=1.3, wrist=RED, skirt=WHITE, long=1.93, pad=40, belt=RED, beads='#c9962e', legs=WHITE, shoes=WHITE, hat='wreath', veil=WHITE,
                    hems=((.97, '#b3222a', 4.4), (.92, '#c9962e', 2.4), (.88, '#b3222a', 1.8))),
}
HIS = {
    'light': dict(top=TEAL, collar=TEAL, rolled=.16, legs=LINEN, trousers=True, belt=LEATHER, shoes=LEATHER, buttons='#d7f0ea'),
    'spring': dict(top=TEAL, open=WHITE, collar=TEAL, legs=LINEN, trousers=True, belt=LEATHER, boots=LEATHER, boot=22, buttons='#d7f0ea'),
    'autumn': dict(top=TEAL, open=CREAM, collar=TEAL, legs=BROWN, trousers=True, belt=TEAL, boots=LEATHER, boot=26, scarf=OCHRE),
    'winter': dict(top=TEAL, coat=.62, pad=13, fur=None, legs=DARK, trousers=True, boots=LEATHER, boot=36, belt=NAVY, buttons='#e9d6a8', hat='wool', felt=OCHRE, scarf=OCHRE, gloves=LEATHER),
    'wedding': dict(top=WHITE, coat=.50, pad=13, stitch=('#b3222a', '#2b1d20'), belt=RED, vest=FELT, wrist=RED, legs=WHITE, trousers=True, boots=DARK, boot=52),
}
HERS_YOUNG = {
    'light': dict(top=CORAL, sleeve=1.2, rolled=.10, wrist=CREAM, skirt=CORAL, long=1.05, pad=20, belt=CREAM, legs=SKIN, shoes=RED, hems=((.90, '#fff6e6', 2.6),)),
    'autumn': dict(top=CORAL, skirt=CORAL, long=1.02, pad=20, belt=LEATHER, legs=CREAM, boots=RED, boot=26, buttons='#fff0c8', scarf=CREAM),
    'winter': dict(top=CORAL, coat=.95, pad=16, fur=FUR, cuff=FUR, belt=RED, legs=CREAM, boots=RED, boot=24, hat='wool', felt=WHITE, ball=CORAL, scarf=WHITE, gloves=RED),
}
HIS_YOUNG = {
    'light': dict(top=OCHRE, rolled=.10, legs=NAVY, trousers=True, belt=NAVY, shoes=LEATHER),
    'autumn': dict(top=SKY, legs=BROWN, trousers=True, belt=SKY, boots=OCHRE, boot=22, scarf=OCHRE, buttons='#fff0c8'),
    'winter': dict(top=SKY, coat=.60, pad=11, fur=None, belt=NAVY, legs=NAVY, trousers=True, boots=OCHRE, boot=22, hat='wool', felt=RED, ball=CREAM, scarf=RED, gloves=RED, buttons='#fff0c8'),
}

WHO = {'she': (SHE, HER), 'he': (HE, HIS), 'girl': (GIRL, HERS_YOUNG), 'boy': (BOY, HIS_YOUNG)}
