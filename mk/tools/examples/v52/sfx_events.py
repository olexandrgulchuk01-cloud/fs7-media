# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.54,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(int(4.2/0.07)): add(key(),6.2+i*0.07+rng.random()*0.01,.22)
add(pop_(),10.65,.55)
for i in range(6): add(pop_(),12.3+i*.5,.38)
for i in range(3): add(pop_(),17.2+i*.55,.4)
add(ding(1568),19.0,.4); add(ding(1760),20.1,.5); add(shimmer(1.0),20.1,.35)
add(boom(),22.5,.8); add(shimmer(1.6),22.6,.8)
add(pop_(),23.88,.6); add(pop_(),26.26,.6); add(ding(1568),26.36,.4); add(pop_(),26.96,.5)
