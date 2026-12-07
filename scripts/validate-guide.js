const fs = require('node:fs');
const path = require('node:path');

const guidePath = path.join(__dirname, '..', 'public', 'guide.xml');

if (!fs.existsSync(guidePath)) {
  console.log('guide.xml has not been generated yet. Run the "Refresh EPG" workflow in GitHub Actions.');
  process.exit(0);
}

const xml = fs.readFileSync(guidePath, 'utf8');
const channelCount = (xml.match(/<channel\\s+[^>]*id=/gi) || []).length;
const programmeCount = (xml.match(/<programme\\s/gi) || []).length;

if (!/^\\s*(<\\?xml[^>]*>\\s*)?<tv(?:\\s|>)/i.test(xml) || !/<\\/tv>\\s*$/i.test(xml)) {
  throw new Error('public/guide.xml is not a complete XMLTV document.');
}
if (channelCount < 1 || programmeCount < 1) {
  throw new Error(`XMLTV guide is empty (channels: ${channelCount}, programmes: ${programmeCount}).`);
}

console.log(`XMLTV guide validated: ${channelCount} channels, ${programmeCount} programmes.`);
