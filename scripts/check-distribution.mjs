import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const json = path => JSON.parse(read(path));
const pkg = json('package.json');
const portable = json('plugin.json');
const claude = json('.claude-plugin/plugin.json');
const skills = readdirSync(new URL('../skills/', import.meta.url), { withFileTypes: true })
  .filter(entry => entry.isDirectory() && !entry.name.startsWith('.'))
  .map(entry => entry.name).sort();

assert.ok(skills.length);
for (const name of skills) {
  const file = read(`skills/${name}/SKILL.md`);
  const frontmatter = file.split(/^---\s*$/m)[1];
  assert.equal(frontmatter?.match(/^name:\s*(\S+)\s*$/m)?.[1], name, name);
}
const grouped = json('skills.sh.json').groupings.flatMap(group => group.skills);
assert.deepEqual(grouped.sort(), skills, 'Group every skill exactly once on skills.sh');
assert.ok(read('README.md').includes(`alt="${skills.length} skills"`), 'Update README skill count');

for (const manifest of [portable, claude]) {
  assert.equal(manifest.name, 'krit');
  assert.equal(manifest.version, pkg.version, 'Keep release versions in sync');
}
const ui = portable.extensions['com.openai'].interface;
for (const path of [ui.logo, ui.composerIcon, claude.icon]) {
  assert.equal(path, './assets/icon.png');
}
assert.ok(readFileSync(new URL('../assets/icon.png', import.meta.url)).length);
for (const path of ['.agents/plugins/marketplace.json', '.claude-plugin/marketplace.json']) {
  const catalog = json(path);
  assert.equal(catalog.name, pkg.name, path);
  const plugin = catalog.plugins.find(item => item.name === portable.name);
  assert.deepEqual(plugin?.source, path.startsWith('.agents') ? { source: 'local', path: './' } : './', path);
}
console.log(`${skills.length} skills, ${portable.name}@${pkg.name} v${pkg.version}, both marketplaces and skills.sh agree.`);
