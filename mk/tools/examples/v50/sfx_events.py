# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.32,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),4.8,.5); add(pop_(),6.48,.5)
for i in range(6): add(pop_(),6.8+i*.35,.35)
add(boom(),11.8,.5)
for i in range(int(2.2/0.07)): add(key(),15.1+i*0.07+rng.random()*0.01,.25)
add(pop_(),17.55,.55)
for i in range(6): add(pop_(),18.5+i*.3,.4); add(ding(1568),18.6+i*.3,.22)
add(ding(1760),20.6,.5); add(shimmer(1.0),20.6,.35)
add(boom(),22.9,.8); add(shimmer(1.6),23.0,.8)
add(pop_(),24.4,.6); add(pop_(),26.8,.6); add(ding(1568),26.9,.4); add(pop_(),28.1,.5)
