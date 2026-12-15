const {chromium}=require('playwright-core'); const http=require('http'),fs=require('fs'),path=require('path');
const [q,out,W,H]=process.argv.slice(2);
const srv=http.createServer((rq,s)=>{const p=path.join(__dirname,decodeURIComponent(rq.url.split('?')[0])); fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return;} s.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html':p.endsWith('.js')?'text/javascript':'application/octet-stream'}); s.end(d);});}).listen(8733);
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--force-color-profile=srgb']});
const pg=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:1}); pg.on('pageerror',e=>console.log('ERR',e.message)); pg.on('console',m=>console.log(m.text()));
await pg.goto('http://localhost:8733/view_id.html?w='+W+'&h='+H+'&'+q); await pg.waitForFunction('window.DONE',null,{timeout:900000});
fs.writeFileSync(out.replace('.png','.json'),await pg.evaluate('window.MATS'));
await pg.screenshot({path:out}); await b.close(); srv.close();})();
