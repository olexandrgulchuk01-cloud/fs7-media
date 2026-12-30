# events
add(whoosh(.4),0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.54,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(19): add(whoosh(.12),4.65+i*0.137,.18)
for i in range(6): add(pop_(),7.81+i*.22,.38)
for i in range(int(1.5/0.07)): add(key(),9.41+i*0.07+rng.random()*0.01,.25)
add(pop_(),11.13,.55)
for i in range(3): add(pop_(),12.13+i*.3,.4); add(ding(1568),12.83+i*.3,.28)
for i in range(3): add(pop_(),14.03+i*.35,.45)
add(boom(),16.93,.45)
for tt in [17.93,18.92]: add(ding(1568),tt,.35)
add(ding(1760),19.92,.5); add(shimmer(1.0),18.66,.35)
add(boom(),21.36,.8); add(shimmer(1.6),21.46,.8)
add(pop_(),22.76,.6); add(pop_(),25.16,.6); add(ding(1568),25.26,.4); add(pop_(),26.46,.5)
