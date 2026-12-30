# events
add(whoosh(.4),0,.45); add(shimmer(1.2),0.18,.5); add(ding(1568),0.38,.35)
add(ding(1760),1.61,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(int(2.8/0.06)): add(key(),4.57+i*0.06+rng.random()*0.01,.3)
for tt in [4.9,5.76,6.6]: add(ding(1568),tt,.28)
add(pop_(),7.48,.55)
for r in range(3): add(pop_(),7.91+r*.25,.4)
for r in range(3): add(ding(1568),9.94+r*.2,.3)
add(boom(),13.64,.45); add(ding(1760),14.2,.45)
add(pop_(),14.86,.4); add(boom(),18.18,.5); add(shimmer(1.0),18.4,.4)
add(boom(),21.28,.8); add(shimmer(1.6),21.38,.8)
for tt in [23.04,23.76,24.62]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),25.8,.5); add(ding(1568),25.89,.4)
