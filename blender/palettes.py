"""(linear rgb, roughness, metallic, glow) per material, per form"""
def c(h): return tuple((((int(h[i:i+2],16)/255)+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))
def pal(paint, paint2, accent, pw, pw2, core, paintR=.34):
    return dict(paint=(c(paint),paintR,.45,0), paint2=(c(paint2),.42,.5,0), accent=(c(accent),.38,.4,0), dark=(c('41454c'),.5,.8,0),
        steel=(c('7d828a'),.38,.95,0), worn=(c('b9b6ae'),.33,1,0), rubber=(c('17181a'),.92,0,0), glass=(c('0a1016'),.06,.6,0),
        core=(c(core),.3,0,1.5), lamp=(c('f3f7ff'),.2,0,1.6), tail=(c('ff2a1c'),.3,0,1.8), black=(c('0e0f11'),.6,.4,0),
        copper=(c('a8643a'),.35,.95,0), paintworn=(c(pw),.36,.75,0), paint2worn=(c(pw2),.36,.8,0), hot=(c('ff7a30'),.4,0,1.6))
CAR   = pal('0f7f86','23282f','e07b39','7fb3b0','8a9098','6ff2ff')
TRUCK = pal('b5522a','d9d2c3','2f3338','d59a78','f0ece2','6ff2ff',.55)
JET   = pal('3d57a0','cfd4dc','c6e04a','9fb0de','f2f4f6','6ff2ff')
PROTO = pal('8c939c','3a3f47','6ff2ff','d6d9dc','8a9098','6ff2ff',.4)
WORLD = dict(paint=(c('a59c8d'),.85,0,0), paint2=(c('c9c3b4'),.6,.35,0), accent=(c('e0752d'),.5,.2,0), dark=(c('33363b'),.6,.6,0),
    steel=(c('7f848b'),.45,.85,0), worn=(c('b4aea2'),.5,.6,0), rubber=(c('1a1b1d'),.9,0,0), glass=(c('10202b'),.08,.6,0), core=(c('6ff2ff'),.3,0,1.5),
    lamp=(c('ffe9c4'),.3,0,1.8), tail=(c('ff3b2a'),.3,0,1.6), black=(c('26272a'),.8,.1,0), copper=(c('9a4a2a'),.6,.4,0),
    paintworn=(c('a07a5c'),.95,0,0), paint2worn=(c('6d7446'),.95,0,0), hot=(c('2f5f86'),.55,.4,0))
TANK = pal('b9c4cf','4c5563','7b5bd6','e6ecf2','8f9aa8','6ff2ff',.5)
BIKE = pal('b3202c','e4e6ea','20242b','e58a86','ffffff','6ff2ff',.26)
NATURE = dict(paint=(c('8f3326'),.8,0,0), paint2=(c('e6e1d6'),.75,0,0), accent=(c('cfa945'),.95,0,0), dark=(c('3a3d42'),.6,.5,0), steel=(c('8a9097'),.45,.8,0), worn=(c('a98a63'),.85,0,0), rubber=(c('3b332d'),.85,0,0),
    glass=(c('1a2f3c'),.08,.5,0), core=(c('6f8f3a'),.95,0,0), lamp=(c('ffe2a8'),.4,0,1.4), tail=(c('4c6b2c'),.95,0,0), black=(c('2a2622'),.85,0,0), copper=(c('5a4331'),.95,0,0), paintworn=(c('80807e'),.95,0,0), paint2worn=(c('2f4a34'),.95,0,0), hot=(c('f3f7fc'),.75,0,0))
SCOUT = {**pal('3a3f46','a3a9b0','5b636d','6d747c','d3d7dc','2f9dff',.60), 'paint2':(c('9aa0a7'),.50,.6,0), 'dark':(c('1f2226'),.55,.6,0), 'steel':(c('666b73'),.40,.95,0), 'lamp':((.42,.72,1),.2,0,3.0), 'core':((.012,.20,1),.3,0,4.5), 'worn':(c('a9adb2'),.36,1,0)}
BLADE = {**pal('860712','15171a','c9ced6','c23a40','5a5f67','ff7a18',.24), 'paint2':(c('17191d'),.33,.35,0), 'dark':(c('1b1d21'),.42,.65,0), 'steel':(c('70757d'),.30,.97,0), 'lamp':((1,.72,.40),.2,0,2.2), 'core':((1,.15,.0),.3,0,.95), 'hot':((1,.11,.0),.4,0,.85), 'worn':(c('b4b8be'),.28,1,0), 'gloss':('paint',), 'inky':True, 'weave':('paint2',)}
RAPTOR = {**pal('4a525b','2c3239','78828d','78838e','59626c','25e0ff',.66), 'paint':(c('4a525b'),.62,.30,0), 'paint2':(c('2b3138'),.58,.40,0), 'dark':(c('202428'),.46,.8,0), 'steel':(c('5d646c'),.36,1,0), 'worn':(c('8f979f'),.34,1,0), 'glass':(c('07222b'),.07,.55,0),
          'core':((.0,.62,1),.3,0,1.25), 'hot':((.0,.55,1),.4,0,1.5), 'lamp':((.25,.85,1),.2,0,1.6), 'inky':True}
TITAN = {**pal('4b5034','33373a','b07a1c','7f7b60','767b7f','ffae1a',.70), 'paint':(c('3d412c'),.74,.10,0), 'paint2':(c('363b3f'),.55,.75,0), 'accent':(c('7d5a1f'),.65,.2,0), 'dark':(c('212325'),.52,.8,0), 'steel':(c('595d60'),.42,.95,0), 'worn':(c('8d8c84'),.40,1,0), 'glass':(c('1a1408'),.10,.5,0),
         'core':((1,.40,.0),.3,0,1.25), 'hot':((1,.30,.0),.4,0,1.2), 'lamp':((1,.62,.12),.2,0,1.6), 'inky':True, 'dusty':('paint','paint2','steel','worn')}
RECON = {**pal('0a3cff','15171a','c9ced6','4f86ff','4d525a','22e6ff',.20), 'paint':((.0,.030,.55),.20,.30,0), 'paintworn':((.03,.16,.85),.24,.5,0), 'paint2':(c('16181b'),.52,.25,0), 'dark':(c('1a1d21'),.46,.65,0), 'steel':(c('6b727b'),.32,.97,0), 'worn':(c('b2b8c0'),.30,1,0),
         'glass':(c('04131c'),.05,.5,0), 'core':((.0,.72,1),.3,0,1.25), 'hot':((.0,.60,1),.4,0,1.3), 'lamp':((.55,.92,1),.2,0,2.4), 'gloss':('paint',), 'inky':True, 'weave':('paint2',)}
