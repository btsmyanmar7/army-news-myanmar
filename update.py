import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json
import datetime
import email.utils
import html
from pathlib import Path

queries = {
 'BTS':'BTS Kpop',
 'RM':'BTS RM',
 'Jin':'BTS Jin',
 'SUGA':'BTS Suga',
 'J-Hope':'BTS J Hope',
 'Jimin':'BTS Jimin',
 'V':'BTS Kim Taehyung',
 'Jungkook':'BTS Jungkook',
 'Concert':'BTS concert',
 'Music':'BTS album music'
}

items=[]
seen=set()

for category,query in queries.items():
 try:
  params=urllib.parse.urlencode({
   'q':query+' when:7d',
   'hl':'en-US','gl':'US','ceid':'US:en'
  })
  url='https://news.google.com/rss/search?'+params
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=25) as r:
   root=ET.fromstring(r.read())
  for item in root.findall('./channel/item')[:12]:
   title=html.unescape(item.findtext('title',''))
   link=item.findtext('link','')
   source=item.findtext('source','')
   date=item.findtext('pubDate','')
   if not title or not link.startswith('https://news.google.com/') or title in seen:
    continue
   seen.add(title)
   try:
    dt=email.utils.parsedate_to_datetime(date).astimezone(datetime.timezone.utc).strftime('%Y-%m-%d')
   except Exception:
    dt=''
   items.append({'title':title,'url':link,'source':source,'date':dt,'category':category})
 except Exception as e:
  print(category,type(e).__name__)

if not items:
 raise SystemExit('No news retrieved')

items.sort(key=lambda x:x['date'],reverse=True)
Path('news.json').write_text(json.dumps({
 'updated':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
 'items':items
},ensure_ascii=False),encoding='utf-8')
print('News retrieved:',len(items))
