// renders node.js passes for the B/W callout; tiny static server in-process (same pattern as the section's shoot_id.js)
const {chromium}=require('/tmp/ps/w/v38/node_modules/playwright-core'); const http=require('http'),fs=require('fs'),path=require('path');
const [mode,pass,W,H,out,scale]=process.argv.slice(2);
const srv=http.createServer((rq,s)=>{const p=path.join(__dirname,decodeURIComponent(rq.url.split('?')[0])); fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return;} s.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html':p.endsWith('.js')?'text/javascript':'application/octet-stream'}); s.end(d);});}).listen(8766);
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--force-color-profile=srgb']});
const pg=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:1}); pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto(`http://localhost:8766/index.html?mode=${mode}&pass=${pass}&w=${W}&h=${H}${scale?'&scale='+scale:''}${process.env.EXPF?'&expf='+process.env.EXPF:''}${process.env.WHITE?'&white=1':''}`);
await pg.waitForFunction('window.DONE===true',null,{timeout:300000});
await (await pg.$('canvas')).screenshot({path:out});
console.log('SCALE',await pg.evaluate(()=>window.SCALE),'FIT',JSON.stringify(await pg.evaluate(()=>window.FIT)));fs.writeFileSync(out+'.json',JSON.stringify(await pg.evaluate(()=>window.KINDS)));
await b.close(); srv.close();})();
