import fs from 'node:fs';
const files={};
for(const [path,name,type] of [['/','index.html','text/html'],['/style.css','style.css','text/css'],['/app.js','app.js','text/javascript'],['/coaches.mjs','coaches.mjs','text/javascript'],['/model.mjs','model.mjs','text/javascript']])files[path]=[type,fs.readFileSync('src/'+name,'utf8')];
files['/yggdrasil.webp']=['image/webp',fs.readFileSync('src/yggdrasil.webp').toString('base64')];
fs.mkdirSync('dist/server',{recursive:true});
fs.writeFileSync('dist/server/index.js','const files='+JSON.stringify(files)+';\n'+fs.readFileSync('src/worker.mjs','utf8'));
