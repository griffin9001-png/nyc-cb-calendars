# Builds ../site.html from template.html plus district shapes, streets and feed base.
# Usage: cd src && python3 build.py   (then: cd .. && node build.js)
import os
h=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(h,f)).read().strip()
t=r('template.html').replace('__CDE__',r('cd2a.txt')+r('cd2b.txt')).replace('__STE__',r('st_all5.json')).replace('__FEED__',r('feed_base.txt'))
open(os.path.join(h,'..','site.html'),'w').write(t)
