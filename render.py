from playwright.sync_api import sync_playwright
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2)
 if Path('index.html').exists():
  p.goto(Path('index.html').resolve().as_uri())
  p.evaluate('document.fonts.ready')
  p.pdf(path='Wealdmere_Report.pdf',prefer_css_page_size=True,print_background=True)
  for w in [390,1120]:
   p.set_viewport_size({'width':w,'height':950})
   for i in range(5):
    p.locator('nav button').nth(i).click()
    assert p.locator('article.live').count()==1
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   p.locator('nav button').nth(1).click()
   p.select_option('select','ST021')
   assert '53.3' in p.inner_text('#detail')
 b.close()
