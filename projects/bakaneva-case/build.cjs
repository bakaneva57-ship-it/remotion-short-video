const fs = require('fs');
const path = require('path');
const base = path.join(__dirname, 'dist');
let html = fs.readFileSync(path.join(base, 'index.html'), 'utf8');
for (const name of fs.readdirSync(path.join(base, 'assets'))) {
  const relative = 'assets/' + name;
  if (!html.includes(relative)) continue;
  const data = fs.readFileSync(path.join(base, relative)).toString('base64');
  const mime = name.endsWith('.mp4') ? 'video/mp4' : name.endsWith('.png') ? 'image/png' : 'image/jpeg';
  html = html.split(relative).join('data:' + mime + ';base64,' + data);
}
fs.writeFileSync(path.join(base, 'bakaneva-case.html'), html);
console.log('Готово: dist/bakaneva-case.html — изображения встроены, интернет для просмотра не нужен.');
