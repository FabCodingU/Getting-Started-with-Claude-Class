#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

// Get package.json to read version
const packageJsonPath = path.join(__dirname, '..', 'package.json');
const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf8'));

// Parse command line arguments
const args = process.argv.slice(2);

// Handle --version flag
if (args.includes('--version') || args.includes('-v')) {
  console.log(packageJson.version);
  process.exit(0);
}

// Handle --help flag
if (args.includes('--help') || args.includes('-h')) {
  console.log('Usage: claude [options]');
  console.log('');
  console.log('Options:');
  console.log('  --version, -v  Show version number');
  console.log('  --help, -h     Show help');
  process.exit(0);
}

// Default behavior
console.log('Claude CLI - use --help for options');
