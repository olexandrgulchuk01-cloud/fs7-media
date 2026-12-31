# events
add(ding(1760),0.0,.55); add(shimmer(1.2),0.2,.45); add(ding(1568),0.5,.35)
add(ding(1760),3.3,.45)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for x in [4.8,5.2,5.62,6.0,6.34,6.7]: add(pop_(),x,.4)
for i in range(3): add(pop_(),7.9+i*.3,.4)
add(boom(),8.9,.45)
for i in range(int(1.6/0.05)): add(key(),12.1+i*0.05+rng.random()*0.01,.3)
for i in range(int(2.6/0.06)): add(key(),14.0+i*0.06+rng.random()*0.01,.25)
add(ding(1568),15.06,.35); add(ding(1568),15.86,.35)
for i in range(5): add(pop_(),16.8+i*.24,.3)
add(boom(),18.7,.5); add(ding(1760),18.85,.4)
add(boom(),20.34,.8); add(shimmer(1.6),20.44,.8)
for tt in [22.08,22.88,23.86]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),25.06,.5); add(ding(1568),25.16,.4)
