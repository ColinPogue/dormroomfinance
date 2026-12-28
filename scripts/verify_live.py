"""Check the actual custom-domain release after GitHub Pages deployment."""
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen

checks={
 '/':'Big plans.',
 '/start-here/':'A better start with money',
 '/tools/student-budget/':'budget-form',
 '/posts/best-credit-card-for-college-students-with-no-credit-history/':'Source notes included.',
 '/search/':'searchStatus',
 '/page/2/':'0; url=https://dormroomfinance.com/posts/page/2/',
 '/posts/page/2/':'rel=canonical href=https://dormroomfinance.com/posts/page/2/>',
 '/posts/best-grocery-stores-for-college-students-on-a-budget/':'/tools/roommate-bill-splitter/',
 '/tools/roommate-bill-splitter/':'roommate-summary',
 '/robots.txt':'Sitemap: https://dormroomfinance.com/sitemap.xml',
 '/sitemap.xml':'https://dormroomfinance.com/',
 '/tools/budget.js':'monthlyIrregular',
 '/drf-mark-v2-32.png':bytes([137,80,78,71,13,10,26,10]),
 '/editorial-policy/':'New articles are researched, generated, checked, and published automatically using AI.',
}
release=os.getenv('GITHUB_SHA') or str(int(time.time()))
# For automatic commits verify the new page itself in addition to the site smoke test.
article_url=None
if os.getenv('GITHUB_SHA'):
 subject=subprocess.check_output(['git','log','-1','--format=%s',release],text=True).strip()
 auto=re.fullmatch(r'Add sourced automated article: ([\w-]+)',subject)
 if auto:
  path='/posts/'+auto.group(1)+'/'
  article_url='https://dormroomfinance.com'+path
  checks[path]='Published automatically.'
for attempt in range(12):
 try:
  for path,expected in checks.items():
   request=Request('https://dormroomfinance.com'+path+'?release='+release,headers={'User-Agent':'DormRoomFinance-Release-Check/1.0','Cache-Control':'no-cache'})
   with urlopen(request,timeout=20) as response:
    assert response.status==200,(path,response.status)
    payload=response.read()
    content=payload if isinstance(expected,bytes) else payload.decode('utf-8')
   assert expected in content,(path,'expected release content missing')
   if article_url and 'https://dormroomfinance.com'+path==article_url:
    assert f'rel=canonical href={article_url}>' in content,'New article canonical URL mismatch'
   if path=='/sitemap.xml':
    urls={node.text for node in ET.fromstring(payload).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    if article_url:
     assert article_url in urls,'New article missing from sitemap'
    assert 'https://dormroomfinance.com/search/' not in urls
    assert 'https://dormroomfinance.com/tools/student-budget/' in urls
    assert len([url for url in urls if '/posts/' in url and url.split('/posts/')[1]])>=100
   if path.endswith('/') and path!='/page/2/':
    assert '2026-11-12-makeover-v1' in content,(path,'release marker missing')
  if article_url:print('Live automated article and sitemap verified',article_url)
  print(f'Live custom-domain checks passed: all {len(checks)} URLs returned HTTP 200 with expected content.')
  break
 except Exception as error:
  last=error
  print('Release check not ready:',str(error))
  if attempt==11:raise
  time.sleep(5)
