import http from 'node:http';import fs from 'node:fs';import path from 'node:path';
import {ROOT} from './planner.mjs';
const i=process.argv.indexOf('--out');const base=path.resolve(ROOT,i<0?'out':process.argv[i+1]);
const mime={'.html':'text/html; charset=utf-8','.json':'application/json; charset=utf-8','.mp4':'video/mp4','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.zip':'application/zip','.md':'text/plain; charset=utf-8'};
const server=http.createServer((req,res)=>{
 try{
  const url=new URL(req.url,'http://localhost');const file=path.resolve(base,'.'+decodeURIComponent(url.pathname==='/'?'/index.html':url.pathname));
  if(!file.startsWith(base+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end('Not found');return;}
  const size=fs.statSync(file).size;const type=mime[path.extname(file)]??'application/octet-stream';
  const range=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range??'');
  if(range){const start=Number(range[1]),end=range[2]?Math.min(size-1,Number(range[2])):size-1;if(start>end||start>=size){res.writeHead(416,{'Content-Range':`bytes */${size}`});res.end();return;}res.writeHead(206,{'Content-Type':type,'Content-Length':end-start+1,'Content-Range':`bytes ${start}-${end}/${size}`,'Accept-Ranges':'bytes'});fs.createReadStream(file,{start,end}).pipe(res);}
  else{res.writeHead(200,{'Content-Type':type,'Content-Length':size,'Accept-Ranges':'bytes'});fs.createReadStream(file).pipe(res);}
 }catch{res.writeHead(400);res.end('Bad request');}
});
const portArg=process.argv.indexOf('--port');const firstPort=Number(portArg<0?3016:process.argv[portArg+1]);
if(!Number.isInteger(firstPort)||firstPort<1024||firstPort>65515)throw new Error('Choose a review port between 1024 and 65515.');
let port=firstPort;
server.on('error',e=>{if(e.code==='EADDRINUSE'&&port<firstPort+20){port++;server.listen(port,'127.0.0.1');}else{console.error(e);process.exitCode=1;}});
server.listen(port,'127.0.0.1',()=>console.log(`Review ready: http://localhost:${port} | ${base}`));
