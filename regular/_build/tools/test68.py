import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':420,'height':900})
        errs=[]; pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///root/w/out/regular.html')
        print(await pg.inner_text('#yearGrid'))
        for setk in ['r2568a','r2568b']:
            keys=await pg.evaluate(f"REG_SETS.find(s=>s.key=='{setk}').subjectKeys")
            for k in keys:
                await pg.evaluate(f"chooseYear('2568'); chooseSet('{setk}'); chooseSubject('{k}'); startQuiz();")
                n=await pg.evaluate("CURRENT.questions.length")
                await pg.evaluate("CURRENT.questions.forEach(q=>document.querySelector('input[name=\"q'+q.n+'\"][value=\"'+q.correct+'\"]').checked=true); doSubmit();")
                sc=await pg.inner_text('#scoreOutOf100')
                broken=await pg.evaluate("[...document.images].filter(i=>i.complete && i.naturalWidth===0).map(i=>i.src)")
                leftover=await pg.evaluate("document.getElementById('questionsRoot').innerHTML.match(/&lt;(b|u|table|tr|td|div)/g)")
                fr=await pg.evaluate("document.querySelectorAll('.frac').length")
                print(k, n, sc, 'broken', broken, 'escaped', leftover, 'fracs', fr)
                if k in ('r2568a_math','r2568b_eng'):
                    await pg.screenshot(path=f'/root/w/s_{k}.png', full_page=True)
                await pg.evaluate("goYears()")
        print('errors', errs)
        await b.close()
asyncio.run(main())
