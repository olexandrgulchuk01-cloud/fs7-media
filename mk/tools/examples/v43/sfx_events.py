# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.3,.5); add(ding(1568),0.4,.35)
add(ding(1760),2.2,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),4.7,.45)
for i in range(int(0.9/0.05)): add(key(),7.4+i*0.05+rng.random()*0.01,.32)
add(pop_(),8.45,.55)
for i in range(6): add(pop_(),9.3+i*.12,.3)
for tt in [11.14,11.94,12.46,13.14]: add(ding(1568),tt,.3)
for tt in [13.95,14.15,14.35,14.55]: add(pop_(),tt,.5)
add(shimmer(1.2),15.0,.4); add(boom(),15.9,.45)
add(boom(),17.5,.5); add(pop_(),17.7,.4)
add(shimmer(1.0),18.3,.4); add(ding(1760),19.9,.45)
add(boom(),21.45,.8); add(shimmer(1.6),21.55,.8)
for tt in [23.24,24.02,24.84]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),25.94,.5); add(ding(1568),26.04,.4)
