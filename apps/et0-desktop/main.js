const { app, BrowserWindow, Menu, shell, dialog } = require('electron');
const path = require('path');
const fs = require('fs');

const stateFile = path.join(app.getPath('userData'), 'window-state.json');
function loadState() {
  try { return JSON.parse(fs.readFileSync(stateFile, 'utf8')); } catch { return {}; }
}
function saveState(win) {
  try {
    if (win.isMinimized()) return;
    fs.writeFileSync(stateFile, JSON.stringify({ ...win.getNormalBounds(), max: win.isMaximized() }));
  } catch {}
}

function createWindow() {
  const st = loadState();
  const win = new BrowserWindow({
    width: st.width || 1360, height: st.height || 860,
    x: st.x, y: st.y, minWidth: 900, minHeight: 600,
    title: 'ET₀ المصحح من NASA POWER',
    icon: path.join(__dirname, 'build', 'icon.png'),
    backgroundColor: '#f5f3ee',
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  if (st.max) win.maximize();
  win.loadFile(path.join(__dirname, 'app', 'index.html'));

  // الروابط الخارجية تُفتح في المتصفح الافتراضي
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/i.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith('file://')) { e.preventDefault(); if (/^https?:/i.test(url)) shell.openExternal(url); }
  });

  // حفظ الملفات المصدّرة (Excel/CSV) بنافذة "حفظ باسم"
  win.webContents.session.on('will-download', (_e, item) => {
    item.once('done', (_ev, state) => {
      if (state === 'completed') {
        const p = item.getSavePath();
        dialog.showMessageBox(win, { type: 'info', message: 'تم حفظ الملف', detail: p, buttons: ['موافق', 'إظهار في المجلد'] })
          .then(r => { if (r.response === 1) shell.showItemInFolder(p); });
      }
    });
  });

  win.webContents.on('did-fail-load', (_e, code, desc, url) => {
    if (url.startsWith('file://')) dialog.showErrorBox('تعذر تحميل التطبيق', `${desc} (${code})`);
  });
  ['resize', 'move', 'close'].forEach(ev => win.on(ev, () => saveState(win)));
  return win;
}

const template = [
  { label: 'ملف', submenu: [{ role: 'quit', label: 'خروج' }] },
  { label: 'عرض', submenu: [
    { role: 'reload', label: 'إعادة تحميل' }, { role: 'togglefullscreen', label: 'ملء الشاشة' },
    { type: 'separator' }, { role: 'zoomIn', label: 'تكبير' }, { role: 'zoomOut', label: 'تصغير' }, { role: 'resetZoom', label: 'الحجم الافتراضي' }
  ] },
  { label: 'مساعدة', submenu: [
    { label: 'بيانات NASA POWER', click: () => shell.openExternal('https://power.larc.nasa.gov/') },
    { label: 'أدوات المطوّر', role: 'toggleDevTools' }
  ] }
];

app.whenReady().then(() => {
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
