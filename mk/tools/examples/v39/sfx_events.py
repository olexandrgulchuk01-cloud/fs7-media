# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.3,.5)
for tt in L[1:]:
    q=.2 if tt in (4.4,11.3,16.9) else .5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(9): add(bloop(),4.55+i*.09,.22)
add(ding(1568),5.95,.4)
add(pop_(),7.4,.5)
for i in range(int(2.5/0.05)): add(key(),8.4+i*0.05+rng.random()*0.01,.34)
add(pop_(),11.05,.6)
for i in range(10): add(bloop(),12.6+i*.03,.12)
for i in range(12): add(pop_(),13.4+i*.08,.22)
add(ding(1760),15.75,.45); add(shimmer(1.0),15.75,.4)
add(snap(),17.9,.7); add(ding(1568),18.0,.4)
add(pop_(),19.55,.5); add(whoosh(.4),19.8,.45); add(ding(1760),20.95,.4)
add(boom(),22.1,.55); add(boom(),23.25,.55)
add(boom(),24.1,.8); add(shimmer(1.6),24.2,.8)
for tt in [25.78,26.5,27.38]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),28.15,.5); add(ding(1568),28.25,.4)
