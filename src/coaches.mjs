const defaultCoach = {name:'Purich ForexMonday', account:'purich.forexmonday'};
const storageKey = 'aurum-followed-coaches-v1';
export function facebookAccount(value) {
  const raw = value.trim();
  const url = new URL(raw.includes('://') ? raw : 'https://' + raw);
  if (!['https:', 'http:'].includes(url.protocol) || !['www.facebook.com','facebook.com','m.facebook.com'].includes(url.hostname) || url.username || url.password || url.port) throw Error('กรุณาใช้ลิงก์บัญชี Facebook');
  const path = url.pathname.replace(/^\/|\/$/g, '').toLowerCase();
  const account = path === 'profile.php' ? url.searchParams.get('id') : path;
  if (!account || (path === 'profile.php' && !/^\d+$/.test(account)) || !/^[a-z0-9.]{1,80}$/.test(account) || /^(groups|reel|watch|share|events|login|marketplace|photo|pages|stories|posts|videos)(\.|$)/.test(account)) throw Error('กรุณาใช้ลิงก์หน้าเพจหรือโปรไฟล์ของโค้ช');
  return account;
}
export function profileLink(account) {
  return 'https://www.facebook.com/' + (/^\d+$/.test(account) ? 'profile.php?id=' : '') + encodeURIComponent(account);
}
export function loadFollowing(storage) {
  const data=storage.getItem(storageKey);
  return data===null ? [{...defaultCoach}] : JSON.parse(data);
}
export function saveFollowing(storage,list) {
  storage.setItem(storageKey,JSON.stringify(list));
}
export function addCoach(list,name,url) {
  const account=facebookAccount(url);
  if(!name.trim()) throw Error('กรุณาใส่ชื่อโค้ช');
  if(list.some(c=>c.account===account)) throw Error('ติดตามบัญชีนี้อยู่แล้ว');
  return [...list,{name:name.trim(),account}];
}
