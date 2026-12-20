import http from 'node:http'
import fs from 'node:fs/promises'
import os from 'node:os'
const html=await fs.readFile(new URL('../offline/index.html',import.meta.url))
const port=Number(process.env.PORT||4173)
const server=http.createServer((req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname
 if(!['GET','HEAD'].includes(req.method)){res.writeHead(405);res.end();return}
 if(path!=='/'&&path!=='/index.html'){res.writeHead(404);res.end('Not found');return}
 res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Content-Length':html.length,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
 res.end(req.method==='HEAD'?undefined:html)
})
server.on('error',e=>{console.error(e.message);process.exitCode=1})
function networkLists(){try{return Object.values(os.networkInterfaces())}catch{return []}}
server.listen(port,'0.0.0.0',()=>{console.log(`Grammar Lab: http://localhost:${port}`);for(const list of networkLists())for(const n of list||[])if(n.family==='IPv4'&&!n.internal)console.log(`Mobile / LAN: http://${n.address}:${port}`);console.log('Ctrl+C to stop. Use only on a trusted local network.')})
