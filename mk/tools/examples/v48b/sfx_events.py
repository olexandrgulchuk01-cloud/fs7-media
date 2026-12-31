# events
add(whoosh(.4),0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.42,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),4.23,.5)
for i in range(int(3.0/0.07)): add(key(),4.93+i*0.07+rng.random()*0.01,.25)
add(pop_(),7.89,.55)
for i in range(8): add(pop_(),8.57+i*.22,.38)
for tt in [10.55,11.53,12.29,12.97,13.77]: add(ding(1568),tt,.3)
for i in range(3): add(pop_(),15.21+i*.35,.45)
add(shimmer(1.0),16.51,.35)
add(boom(),18.76,.5); add(ding(1760),20.06,.45)
add(boom(),21.66,.8); add(shimmer(1.6),21.76,.8)
add(pop_(),23.26,.6); add(pop_(),24.95,.6); add(ding(1568),25.05,.4); add(pop_(),26.85,.5)
