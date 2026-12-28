"""word times and scene sounds of the two small Shorts (kulube: the phone hut, dutch: the language)"""
import os, json
import short as Q
def yukle(n):
    g = globals(); W = json.load(open(os.path.join(Q.HERE, n + ".json"))); g["at"] = at = Q.Z.finder(W); g.update(NAME=n, WD=W, TALK=W[-1][1], TOTAL=W[-1][1] + 2.2, OUT=Q.OUT)
    if n == "kulube": g["T"] = dict(op=at("But open the"), be=at("It belongs to"), sv=at("Sometimes to several"), wy=at("So why is"), bc=at("Because when something"), im=at("is it modern"), iw=at("They ask what"), ki=at("And a telephone"), di=at("can interrupt dinner"), so=at("So in many"), jn=at("Just not in"), wa=at("Want to make"), tw=at("Take a walk"), en=at("So where does"))
    else: g["T"] = dict(nd=at("is not Dutch"), kg=at("It's a kind"), hm=at("And most Amish"), hw=at("So how did"), ce=at("In the 1700s"), fr=at("They came from"), al=at("Alsace today in"), pl=at("the Palatinate in"), la=at("And their language"), wy=at("But why call"), oe=at("In older English"), gs=at("German speakers The"), ns=at("The name stuck"), no=at("Today there are"), am=at("But in Pennsylvania"), oh=at("Ohio and Indiana"), ind=at("Indiana you can"), st=at("you can still"), en=at("What language do"))
    g["SHOTS"] = sorted((v, k) for k, v in T.items())
def sesler(amb, tap):
    t = T
    if NAME == "kulube": amb("koy", .1, t["bc"], -44, i=.4); amb("telefon", t["ki"] + .3, t["so"], -42, i=.1, o=.4); amb("koy", t["so"], t["en"], -44); [tap(t[k], .07) for k in ("op", "sv", "iw", "jn", "tw", "en")]
    else: amb("koy", t["hm"], t["hw"] + .2, -44, i=.4, o=.6); amb("liman", t["ce"], t["fr"] + .4, -44); [tap(t[k], .07) for k in ("nd", "kg", "al", "pl", "gs", "ns", "am", "oh", "ind", "en")]; amb("koy", t["en"], TOTAL, -44)
