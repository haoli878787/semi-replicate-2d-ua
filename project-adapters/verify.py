from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(offline=True,viewport={'width':360,'height':640})
 page.on('pageerror',lambda e:print(e))
 page.goto(Path('森林向上-武器进化试玩.html').resolve().as_uri())
 page.wait_for_function('ready')
 page.mouse.move(180,450);page.mouse.down();page.mouse.move(180,330)
 print(page.evaluate("""()=>{for(let i=0;i<7500;i++)update(1/48);paint();return [dog,activeSection,trees.length,money,level]}"""))
 page.mouse.up();page.screenshot(path='film_up/long.png')
 b.close()
