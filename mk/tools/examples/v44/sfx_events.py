# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),2.2,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),3.0,.45); add(pop_(),4.3,.45); add(shimmer(1.0),5.1,.4)
for i in range(int(3.6/0.06)): add(key(),8.3+i*0.06+rng.random()*0.01,.3)
for tt in [9.1,10.4,11.5]: add(ding(1568),tt,.28)
add(pop_(),12.1,.55)
for tt in [12.76,13.82,15.06,15.88]: add(pop_(),tt,.45); add(ding(1568),tt+.1,.25)
add(shimmer(1.2),15.06,.4); add(ding(1760),17.2,.4)
for tt in [18.4,18.94,19.46,19.76]: add(pop_(),tt,.4)
add(boom(),20.64,.5); add(ding(1760),20.8,.4)
add(boom(),23.0,.8); add(shimmer(1.6),23.1,.8)
for tt in [24.78,25.6,26.58]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),27.52,.5); add(ding(1568),27.62,.4)
