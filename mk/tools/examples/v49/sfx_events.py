# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.54,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(19): add(whoosh(.12),4.7+i*0.137,.18)
for i in range(6): add(pop_(),7.9+i*.22,.38)
for i in range(int(1.5/0.07)): add(key(),9.5+i*0.07+rng.random()*0.01,.25)
add(pop_(),11.25,.55)
for i in range(3): add(pop_(),12.3+i*.3,.4); add(ding(1568),13.0+i*.3,.28)
for i in range(3): add(pop_(),14.2+i*.35,.45)
add(boom(),17.1,.45)
for tt in [18.1,19.1]: add(ding(1568),tt,.35)
add(ding(1760),20.1,.5); add(shimmer(1.0),18.84,.35)
add(boom(),21.6,.8); add(shimmer(1.6),21.7,.8)
add(pop_(),23.0,.6); add(pop_(),25.4,.6); add(ding(1568),25.5,.4); add(pop_(),26.7,.5)
