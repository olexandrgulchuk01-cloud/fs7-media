# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.3,.5); add(ding(1568),0.4,.35)
add(boom(),3.1,.45)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),7.6,.4)
for (a,b) in [(7.5,8.4),(8.5,9.1),(9.14,9.8)]:
    for i in range(int((b-a)/0.06)): add(key(),a+i*0.06+rng.random()*0.01,.3)
add(pop_(),11.4,.55); add(ding(1568),11.45,.35)
add(boom(),12.45,.5)
for i in range(3): add(pop_(),12.6+i*.3,.4)
add(shimmer(1.0),14.2,.4)
for i in range(int(1.1/0.05)): add(key(),17.9+i*0.05+rng.random()*0.01,.34)
add(pop_(),19.2,.6)
add(pop_(),20.0,.5)
add(snap(),21.5,.6)
add(ding(1760),22.65,.55); add(shimmer(1.2),22.65,.5)
add(boom(),23.2,.8); add(shimmer(1.6),23.3,.8)
for tt in [25.26,26.02,26.88]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),28.4,.5); add(ding(1568),28.5,.4)
