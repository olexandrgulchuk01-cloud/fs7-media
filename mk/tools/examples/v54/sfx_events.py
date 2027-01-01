# events
add(whoosh(.4),0.0,.5); add(boom(),0.15,.55); add(ding(1568),0.5,.3)
for tt in L[1:]:
    add(whoosh(.35),tt-.12,.5); add(pop_(),tt-.08,.3)
for k in [7.54, 11.36, 14.54, 16.7, 24.58, 26.44, 30.5, 40.26, 43.28, 44.38, 46.56, 48.98, 49.58]: add(pop_(),k,.4)
for i in range(6): add(pop_(),16.7+i*.08,.25)
add(ding(1568),16.7+2.2,.4); add(shimmer(1.0),24.58,.4)
for i in range(5): add(pop_(),26.44+i*.35,.35)
add(shimmer(1.2),30.5,.5)
for i in range(int(1.6/0.06)): add(key(),40.26+i*0.06+rng.random()*0.01,.18)
add(ding(1760),44.38,.45)
add(boom(),46.56,.8); add(shimmer(1.6),46.56+.1,.7)
