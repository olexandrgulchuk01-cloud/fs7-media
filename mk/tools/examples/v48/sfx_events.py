# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),1.42,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),4.3,.5)
for i in range(int(3.0/0.07)): add(key(),5.0+i*0.07+rng.random()*0.01,.25)
add(pop_(),8.0,.55)
for i in range(8): add(pop_(),8.75+i*.22,.38)
for tt in [10.78,11.8,12.7,13.42,14.22]: add(ding(1568),tt,.3)
for i in range(3): add(pop_(),15.7+i*.35,.45)
add(shimmer(1.0),17.0,.35)
add(boom(),19.35,.5); add(ding(1760),20.65,.45)
add(boom(),22.3,.8); add(shimmer(1.6),22.4,.8)
add(pop_(),23.9,.6); add(pop_(),25.6,.6); add(ding(1568),25.7,.4); add(pop_(),27.5,.5)
