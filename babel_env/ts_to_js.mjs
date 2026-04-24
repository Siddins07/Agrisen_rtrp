import fs from 'fs';
import path from 'path';
import { globSync } from 'glob';
import babel from '@babel/core';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const frontendDir = path.resolve(__dirname, '../frontend');
const srcDir = path.resolve(frontendDir, 'src');
const files = globSync('**/*.{ts,tsx}', { cwd: srcDir, absolute: true });

console.log(`Found ${files.length} ts/tsx files to process in ${srcDir}`);

files.forEach((file) => {
    const isTSX = file.endsWith('.tsx');
    const ext = isTSX ? '.jsx' : '.js';
    const content = fs.readFileSync(file, 'utf-8');

    try {
        const result = babel.transformSync(content, {
            filename: file,
            plugins: [
                ['@babel/plugin-transform-typescript', { isTSX }]
            ],
            babelrc: false,
            configFile: false,
            retainLines: true
        });

        if (result && result.code) {
            const newFilePath = file.replace(/\.tsx?$/, ext);
            fs.writeFileSync(newFilePath, result.code, 'utf-8');
            fs.unlinkSync(file);
            console.log(`Converted: ${path.relative(srcDir, file)} -> ${path.basename(newFilePath)}`);
        }
    } catch (e) {
        console.error(`Error processing ${file}:`, e);
    }
});

// Rename vite.config.ts to .js
const viteConfigTs = path.join(frontendDir, 'vite.config.ts');
if (fs.existsSync(viteConfigTs)) {
    const content = fs.readFileSync(viteConfigTs, 'utf-8');
    try {
        const result = babel.transformSync(content, {
            filename: Object.keys({}).length === 0 ? "vite.config.ts" : viteConfigTs,
            plugins: [['@babel/plugin-transform-typescript', { isTSX: false }]],
            retainLines: true
        });
        fs.writeFileSync(path.join(frontendDir, 'vite.config.js'), result.code, 'utf-8');
        fs.unlinkSync(viteConfigTs);
        console.log("Converted: vite.config.ts -> vite.config.js");
    } catch(e) {}
}

