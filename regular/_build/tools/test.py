import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':420,'height':900})
        errs=[]; pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///root/w/out/regular.html')
        await pg.screenshot(path='/root/w/s1.png')
        # go through every subject: answer correctly for all, submit, check 100
        keys=await pg.evaluate("Object.keys(SUBJECTS)")
        for k in keys:
            await pg.evaluate(f"chooseYear(SUBJECTS['{k}'] && YEARS_META[0].year); CURRENT_SET=REG_SETS[0]; chooseSubject('{k}'); startQuiz();")
            n=await pg.evaluate("CURRENT.questions.length")
            await pg.evaluate("CURRENT.questions.forEach(q=>document.querySelector('input[name=\"q'+q.n+'\"][value=\"'+q.correct+'\"]').checked=true); doSubmit();")
            sc=await pg.inner_text('#scoreOutOf100')
            broken=await pg.evaluate("[...document.images].filter(i=>i.complete && i.naturalWidth===0).map(i=>i.src)")
            leftover=await pg.evaluate("document.getElementById('questionsRoot').innerHTML.match(/&lt;(b|u|table|tr|td)/g)")
            fr=await pg.evaluate("document.querySelectorAll('.frac').length")
            print(k, n, sc, 'broken', broken, 'escapedTags', leftover, 'fracs', fr)
            if k.endswith('math'): await pg.screenshot(path='/root/w/s_math.png', full_page=False)
            await pg.evaluate("goYears()")
        print('errors', errs)
        await b.close()
asyncio.run(main())
