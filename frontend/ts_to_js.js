import fs from 'fs';
import path from 'path';
import { globSync } from 'glob';
import babel from '@babel/core';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Find all TS/TSX files in src folder (except vite.config.ts if it's there)
const srcDir = path.resolve(__dirname, 'src');
const files = globSync('**/*.{ts,tsx}', { cwd: srcDir, absolute: true });

console.log(`Found ${files.length} ts/tsx files to process.`);

files.forEach((file) => {
    // Process only .ts / .tsx
    const isTSX = file.endsWith('.tsx');
    const ext = isTSX ? '.jsx' : '.js';
    
    // Read file
    const content = fs.readFileSync(file, 'utf-8');

    // Make sure we only compile Typescript, NO other syntactical changes.
    // We use isTSX to tell babel whether it should expect jsx syntax.
    try {
        const result = babel.transformSync(content, {
            filename: file,
            plugins: [
                ['@babel/plugin-transform-typescript', { isTSX }]
            ],
            // Disable default config
            babelrc: false,
            configFile: false,
            // Retain original formatting layout as much as possible
            retainLines: true
        });

        if (result && result.code) {
            // Write to new js/jsx file
            const newFilePath = file.replace(/\.tsx?$/, ext);
            fs.writeFileSync(newFilePath, result.code, 'utf-8');
            
            // Delete original file
            fs.unlinkSync(file);
            console.log(`Converted: ${path.relative(__dirname, file)} -> ${path.basename(newFilePath)}`);
        }
    } catch (e) {
        console.error(`Error processing ${file}:`, e);
    }
});
