const fs = require('fs');
const path = require('path');

const dir = path.join(__dirname, 'content');
const files = ['modules_1_3', 'modules_4_6', 'modules_7_9', 'modules_10_12'];

// Load roadmap
const roadmap = JSON.parse(fs.readFileSync(path.join(__dirname, 'roadmap.json'), 'utf8'));

// Merge all modules
const modules = {};
files.forEach(f => {
  const data = JSON.parse(fs.readFileSync(path.join(dir, f + '.json'), 'utf8'));
  Object.entries(data).forEach(([key, value]) => {
    modules[key] = value;
  });
});

// Build PLATFORM_DATA
const platformData = {
  roadmap: {
    title: roadmap.title,
    description: roadmap.description,
    categories: roadmap.categories
  },
  modules: modules
};

// Write data.js
const output = 'const PLATFORM_DATA = ' + JSON.stringify(platformData, null, 0) + ';\n';
fs.writeFileSync(path.join(__dirname, 'data.js'), output, 'utf8');

console.log('data.js assembled successfully!');
console.log('Total modules:', Object.keys(modules).length);
console.log('File size:', (Buffer.byteLength(output) / 1024).toFixed(1) + ' KB');
