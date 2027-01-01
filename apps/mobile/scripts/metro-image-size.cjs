// Expo SDK 54's Metro expects image-size v1 to accept paths. The patched v2
// parser accepts bytes, so read the asset before passing it to the parser.
const {readFileSync, writeFileSync} = require('node:fs');
const {createRequire} = require('node:module');
const {dirname, join} = require('node:path');

const expoRequire = createRequire(require.resolve('@expo/metro/package.json'));
const metroManifest = expoRequire.resolve('metro/package.json');
const metroRequire = createRequire(metroManifest);
const imageSizeManifest = join(dirname(metroRequire.resolve('image-size')), '..', '..', 'package.json');
if (require(metroManifest).version !== '0.83.3' ||
    require(imageSizeManifest).version !== '2.0.3') {
  throw new Error('Verify or remove the Metro asset patch when updating the pinned dependencies.');
}

const file = join(dirname(metroManifest), 'src', 'Assets.js');
const original = readFileSync(file, 'utf8');
const before = 'const isImageInput = assetInfo.files[0].includes(".zip/")';
const oldInput = [
  before,
  '    ? _fs.default.readFileSync(assetInfo.files[0])',
  '    : assetInfo.files[0];',
].join('\n');
const newInput = 'const isImageInput = isImage ? _fs.default.readFileSync(assetInfo.files[0]) : null;';

if (original.includes(newInput)) process.exit(0);
if (!original.includes(oldInput) || original.indexOf(oldInput) !== original.lastIndexOf(oldInput)) {
  throw new Error('Unexpected Metro Assets.js. Review the image-input compatibility patch.');
}
writeFileSync(file, original.replace(oldInput, newInput));
