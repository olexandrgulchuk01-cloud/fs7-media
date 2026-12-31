# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.9,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
for i in range(int(2.8/0.06)): add(key(),5.0+i*0.06+rng.random()*0.01,.3)
for tt in [5.32,6.24,7.08]: add(ding(1568),tt,.28)
add(pop_(),7.95,.55)
for r in range(3): add(pop_(),8.4+r*.25,.4)
for r in range(3): add(ding(1568),10.54+r*.2,.3)
add(boom(),14.3,.45); add(ding(1760),14.9,.45)
add(pop_(),15.6,.4); add(boom(),17.0,.5); add(shimmer(1.0),17.2,.4)
add(boom(),18.36,.8); add(shimmer(1.6),18.46,.8)
for tt in [20.16,21.02,22.04]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),23.18,.5); add(ding(1568),23.28,.4)
