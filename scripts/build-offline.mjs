import { readFile, writeFile } from 'node:fs/promises'

const dist = new URL('../dist/', import.meta.url)
let page = await readFile(new URL('index.html', dist), 'utf8')
const scripts = [...page.matchAll(/<script type="module"[^>]* src="(\.\/assets\/[^"]+)"[^>]*><\/script>/g)]
const styles = [...page.matchAll(/<link rel="stylesheet"[^>]* href="(\.\/assets\/[^"]+)"[^>]*>/g)]
if (scripts.length !== 1 || styles.length !== 1 || /rel="modulepreload"/.test(page)) {
  throw new Error('Expected one Vite script, one stylesheet, and no external chunks')
}
const [script, css] = await Promise.all([scripts[0],styles[0]].map(([,path])=>readFile(new URL(path,dist),'utf8')))
page = page.replace(scripts[0][0],()=>'<script type="module">\n'+script.replace(/<\/script/gi,'<\\/script')+'\n</script>')
page = page.replace(styles[0][0],()=>'<style>\n'+css+'\n</style>')
await writeFile(new URL('../offline/index.html',import.meta.url),page)
