# Builds ../site.html from template.html plus district shapes, streets, feed base and the GoatCounter code (goatcounter.txt; empty = no analytics).
# Usage: cd src && python3 build.py   (then: cd .. && node build.js)
import os
h=os.path.dirname(os.path.abspath(__file__));r=lambda f:open(os.path.join(h,f)).read().strip()
import hashlib
g=r('geo.template.js').replace('__CDE__',r('cd_dcp.json')).replace('__STE__',r('st_cscl.json')).replace('__PKE__',r('parks.json'))+'\n'
open(os.path.join(h,'..','geo.js'),'w').write(g)
t=r('template.html').replace('__GEOV__',hashlib.sha1(g.encode()).hexdigest()[:10]).replace('__FEED__',r('feed_base.txt'))
open(os.path.join(h,'..','site.html'),'w').write(t)

# The tea page: shares the meetings page's base CSS, header, tabs, topic colours and icon sprite.
import re
src=r('template.html');css=src[src.index('<style>')+7:src.index('</style>')]
KEEP=(':root{color-scheme',':root[data-theme','*{','body{','h1{','button{','button.ghost','select{','input[type=text]','.fld{','.sub{','.ic{','.vh{','h1 .nyc','#home{','.thm{','.tabs','@media(max-width:600px){.tabs','button:focus-visible','.tc-','.top h1{margin','.top h1 a','body.scrolled .top{','body.scrolled .top h1{transform:scale(.55)}')
base='\n'.join(l for l in css.split('\n') if l.startswith(KEEP))
base+='\n'+next(l for l in css.split('\n') if l.startswith('.top{position:sticky'))
sprite=re.search(r'<svg xmlns="http://www.w3.org/2000/svg" style="display:none".*?</svg>',src,re.S).group(0)
tea=r('tea.html').replace('__BASECSS__',base).replace('__SPRITE__',sprite)
open(os.path.join(h,'..','tea.html'),'w').write(tea)
