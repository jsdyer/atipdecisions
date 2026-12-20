from pathlib import Path
import contextlib,csv,http.server,socketserver,threading
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'dist'),**kwargs)
 def log_message(self,*args):pass
with socketserver.TCPServer(('127.0.0.1',0),Handler) as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sync_playwright() as p:
  browser=p.chromium.launch();page=browser.new_page(viewport={'width':1280,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  held=[]
  page.route('**/data/current.json',lambda route:held.append(route))
  page.goto(f'http://127.0.0.1:{server.server_address[1]}/',wait_until='domcontentloaded')
  latest=page.inner_text('#captured_at')
  assert latest and 'UTC' in page.inner_text('#checked_at')
  assert page.is_disabled('#previous') and page.is_disabled('#next')
  page.fill('#query','zzzz_no_such_record_5938')
  held[0].continue_()
  page.locator('#empty').wait_for(timeout=60000)
  assert page.locator('#rows tr').count()==0
  page.get_by_role('button',name='Late responses').click()
  assert page.input_value('#filter-issues')=='Delay / deemed refusal' and page.input_value('#query')==''
  assert page.locator('#rows tr').count()>0
  page.click('#read-first')
  first = page.inner_text('#detail h3')
  assert page.is_disabled('.reader button:first-child')
  page.click('.reader button:last-child')
  assert page.inner_text('#detail h3') != first
  page.click('#detail a:last-child')
  assert page.locator('#rows button').nth(1).evaluate('(e)=>e===document.activeElement')
  page.click('#clear')
  assert page.input_value('#filter-issues')==''
  page.locator('#rows tr button').first.click();assert page.locator('#detail').is_visible()
  assert page.locator('#detail a').first.get_attribute('href').startswith('https://www.oic-ci.gc.ca/')
  with page.expect_download() as download:page.locator('#export').click()
  assert download.value.suggested_filename.endswith('.csv')
  with download.value.path().open(encoding='utf-8',newline='') as stream:
   exported=list(csv.DictReader(stream))
  assert all(bool(r['Original report']) != bool(r['Official listing search']) for r in exported)
  direct=next(r for r in exported if r['Original report'])
  listing=next(r for r in exported if r['Official listing search'])
  for row,label,key in [(listing,'Search the official decision index','Official listing search'),
                        (direct,'Open the official document','Original report')]:
   page.fill('#query',row['Published decision'])
   page.get_by_role('button',name=row['Published decision'],exact=True).first.click()
   anchor=page.locator('#detail a').first
   assert label in anchor.inner_text() and anchor.get_attribute('href')==row[key]
   assert row[key].startswith('https://www.oic-ci.gc.ca/en/')
  assert '/en/decisions?search_api_fulltext=' in listing['Official listing search']
  page.fill('#query','zzzz_no_such_record_5938')
  assert page.locator('#detail').is_hidden()
  page.fill('#query','')
  capture=page.locator('#snapshot option').nth(1).get_attribute('value')
  page.route('**/'+capture,lambda route:route.abort(),times=1)
  page.select_option('#snapshot',index=1)
  page.get_by_text('Could not load that capture.',exact=False).wait_for()
  assert page.input_value('#snapshot')=='current' and page.is_enabled('#export')
  page.locator('#rows tr button').first.click()
  page.select_option('#snapshot',index=1)
  page.locator('#detail').wait_for(state='hidden')
  assert page.inner_text('#captured_at')==latest and 'earlier' in page.inner_text('#status')
  assert page.input_value('#snapshot')==capture and not page.inner_text('#snapshot-note')
  # Choose from the loaded archive, which may predate today's first listing.
  with page.expect_download() as download:page.locator('#export').click()
  with download.value.path().open(encoding='utf-8',newline='') as stream:
   listing=next(r for r in csv.DictReader(stream) if r['Official listing search'])
  page.fill('#query',listing['Published decision'])
  page.get_by_role('button',name=listing['Published decision'],exact=True).first.click()
  assert page.locator('#detail a').first.get_attribute('href')==listing['Official listing search']
  page.click('#clear')
  page.locator('body').press('Control+Home');(ROOT/'browser-checks').mkdir(exist_ok=True);page.screenshot(path=str(ROOT/'browser-checks/desktop.png'),full_page=True)
  page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(ROOT/'browser-checks/mobile.png'),full_page=True)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), 'Mobile viewport overflow'
  page.set_viewport_size({'width':320,'height':740})
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert not errors,errors
  browser.close()
 server.shutdown()
print('Desktop/mobile flows and CSV passed')
