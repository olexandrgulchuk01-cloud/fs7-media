# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.94,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),4.4,.5)
for i in range(int(1.7/0.07)): add(key(),5.6+i*0.07+rng.random()*0.01,.22)
add(pop_(),7.5,.55)
for i in range(10): add(pop_(),8.3+i*.42,.32)
add(ding(1568),12.1,.45); add(shimmer(1.0),12.1,.3)
for i in range(5): add(pop_(),13.3+i*.42,.36)
add(ding(1568),15.75,.4); add(ding(1760),16.9,.45)
add(pop_(),17.2,.5); add(pop_(),18.4,.55)
add(boom(),20.22,.8); add(shimmer(1.6),20.3,.8)
add(pop_(),21.82,.6); add(pop_(),24.36,.6); add(ding(1568),24.46,.4); add(pop_(),25.16,.5)
