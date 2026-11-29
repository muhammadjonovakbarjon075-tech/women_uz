// Maxfiylik siyosati sahifasi: tanlangan tildagi matnni ko'rsatish
import { getLang, applyI18n, onLangChange, mountLangSwitch } from './i18n.js';

const show = () => document.querySelectorAll('[data-doc-lang]').forEach((a) => (a.hidden = a.dataset.docLang !== getLang()));
applyI18n();
show();
mountLangSwitch(document.querySelector('.lang-switch'));
onLangChange(show);
