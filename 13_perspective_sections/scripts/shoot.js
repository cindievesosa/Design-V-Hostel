const {chromium}=require('playwright-core'); const http=require('http'),fs=require('fs'),path=require('path');
const [q,out,W,H]=process.argv.slice(2);
const srv=http.createServer((rq,s)=>{const p=path.join(__dirname,decodeURIComponent(rq.url.split('?')[0])); fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return;} s.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html':p.endsWith('.js')?'text/javascript':p.endsWith('.json')?'application/json':'application/octet-stream'}); s.end(d);});}).listen(8732);
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage({viewport:{width:+W,height:+H}}); pg.on('console',m=>console.log(m.text())); pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto('http://localhost:8732/view.html?w='+W+'&h='+H+'&'+q); await pg.waitForFunction('window.DONE',null,{timeout:900000}); await pg.screenshot({path:out,omitBackground:true}); await b.close(); srv.close();})();
