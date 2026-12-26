# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.3,.5); add(ding(1568),0.4,.35)
add(ding(1760),2.5,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(boom(),3.55,.45)
for tt in [5.46,6.06,6.4]: add(pop_(),tt,.45)
for tt in [8.9,9.54,10.28,10.88,11.62]: add(pop_(),tt,.5); add(ding(1568),tt+.2,.25)
for tt in [12.9,13.5,14.1]: add(pop_(),tt,.45)
add(shimmer(1.2),15.4,.4); add(ding(1760),16.6,.45)
for tt in [17.9,18.3,18.7]: add(pop_(),tt,.4)
add(ding(1568),19.85,.5); add(shimmer(1.0),19.9,.4)
add(boom(),21.35,.8); add(shimmer(1.6),21.45,.8)
for tt in [23.24,23.98,24.84]: add(pop_(),tt,.6); add(ding(1760),tt+.4,.4)
add(whoosh(.5),26.0,.5); add(ding(1568),26.1,.4)
