# Builds ../site.html from template.html plus district shapes, streets and feed base.
# Usage: cd src && python3 build.py   (then: cd .. && node build.js)
import os
h=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(h,f)).read().strip()
import hashlib
g=r('geo.template.js').replace('__CDE__',r('cd2a.txt')+r('cd2b.txt')).replace('__STE__',r('st_all5.json'))+'\n'
open(os.path.join(h,'..','geo.js'),'w').write(g)
t=r('template.html').replace('__GEOV__',hashlib.sha1(g.encode()).hexdigest()[:10]).replace('__FEED__',r('feed_base.txt'))
open(os.path.join(h,'..','site.html'),'w').write(t)
