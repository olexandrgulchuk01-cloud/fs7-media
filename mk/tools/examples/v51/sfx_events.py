# events
add(whoosh(.4),0.0,.45); add(shimmer(1.2),0.2,.5); add(ding(1568),0.4,.35)
add(ding(1760),2.3,.4)
for tt in L[1:]:
    q=.5
    add(whoosh(.35),tt-.12,q); add(pop_(),tt-.08,q*.6)
add(pop_(),6.35,.5); add(pop_(),6.9,.5)
for j in range(4): add(pop_(),8.8+j*.25,.35)
for j in range(4): add(key(),9.6+j*.45,.25)
for j in range(4): add(ding(1568),10.94+j*.35,.22)
for i in range(4): add(pop_(),12.6+i*.55,.4)
add(ding(1760),14.4,.45); add(shimmer(1.0),14.4,.3)
add(pop_(),16.45,.5); add(pop_(),17.0,.5)
add(boom(),19.66,.55)
add(boom(),22.84,.8); add(shimmer(1.6),22.9,.8)
add(pop_(),24.22,.6); add(pop_(),26.46,.6); add(ding(1568),26.56,.4); add(pop_(),27.24,.5)
