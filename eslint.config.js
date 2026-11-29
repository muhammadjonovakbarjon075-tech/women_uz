import globals from 'globals';
import js from '@eslint/js';

export default [
  { ignores: ['dist/**', 'node_modules/**', 'public/wasm/**'] },
  js.configs.recommended,
  {
    files: ['src/**/*.js'],
    languageOptions: { ecmaVersion: 2024, sourceType: 'module', globals: { ...globals.browser } },
  },
  {
    files: ['public/sw.js'],
    languageOptions: { ecmaVersion: 2024, sourceType: 'script', globals: { ...globals.serviceworker } },
  },
  {
    files: ['server/**/*.js', 'scripts/**/*.mjs', 'tests/**/*.mjs', '*.config.js'],
    languageOptions: { ecmaVersion: 2024, sourceType: 'module', globals: { ...globals.node } },
  },
  {
    rules: {
      'no-unused-vars': ['error', { argsIgnorePattern: '^_', caughtErrors: 'none' }],
      'no-empty': ['error', { allowEmptyCatch: true }],
      eqeqeq: ['error', 'smart'],
      'no-implicit-globals': 'error',
      'prefer-const': 'warn',
      // Tashqi nomni (masalan, tarjima funksiyasi t) to'sib qo'yadigan o'zgaruvchilarni taqiqlaymiz
      'no-shadow': ['error', { hoist: 'functions', allow: ['_', 'e', 'p', 'r', 'd', 's', 'm', 'b', 'i', 'k', 'x', 'c', 'n', 'v'] }],
    },
  },
];
