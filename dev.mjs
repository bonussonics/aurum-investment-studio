import http from 'node:http';
import worker from './dist/server/index.js';
const args=process.argv.slice(2),port=Number(args[args.indexOf('--port')+1])||Number(process.env.PORT)||5173;
http.createServer(async(req,res)=>{try{const response=await worker.fetch(new Request('http://localhost'+req.url),process.env);res.writeHead(response.status,Object.fromEntries(response.headers));res.end(Buffer.from(await response.arrayBuffer()))}catch{res.writeHead(500);res.end()}}).listen(port,'0.0.0.0');
