# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),2.2,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(int(3.7/0.06)): add(key(),6.9+i*0.06+rng.random()*0.01,.3)
for tt in [7.2,8.3,9.7]: add(ding(1568),tt,.28)
add(pop_(),10.85,.55)
for i in range(5): add(pop_(),11.6+i*.2,.35)
for tt in [14.7,15.0,15.3,15.6]: add(pop_(),tt,.4); add(ding(1568),tt+.5,.2)
for i in range(5): add(pop_(),16.95+i*.15,.3)
add(shimmer(1.2),17.6,.4); add(boom(),18.98,.5); add(ding(1760),19.1,.4)
for i in range(4): add(pop_(),20.2+i*.4,.45)
add(boom(),22.44,.8); add(shimmer(1.6),22.54,.8)
for tt in [24.34,25.2,26.24]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),27.16,.5); add(ding(1568),27.26,.4)
