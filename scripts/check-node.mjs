// Node.js versiyasini tekshirish: node:sqlite 22.13+ da bayroqsiz ishlaydi.
const [major, minor] = process.versions.node.split('.').map(Number);
if (major < 22 || (major === 22 && minor < 13)) {
  console.error(`\n❌ Node.js ${process.versions.node} juda eski. MIRRA uchun Node.js 22.13 yoki yangiroq kerak.`);
  console.error('   Yuklab olish: https://nodejs.org (LTS versiyani tanlang)\n');
  process.exit(1);
}
