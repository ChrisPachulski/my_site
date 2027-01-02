import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import { defineConfig, globalIgnores } from 'eslint/config'

export default defineConfig([
  globalIgnores(['dist', 'dist-ssr', '_archive', '.agents', 'test-results', 'playwright-report', '.claude', 'v2', 'storyboard', 'world-models/**/vendor', 'src/**/vendor']),
  {
    files: ['scripts/**/*.mjs', 'tests/**/*.mjs'],
    extends: [js.configs.recommended],
    languageOptions: { globals: { ...globals.node, ...globals.browser } },
  },
  {
    files: ['scripts/check-{door,interior,sound,village}.mjs', 'scripts/village/switch.mjs'],
    // What a check waits by (scripts/village/clock.mjs) is called by these names, and a name of its own over one of them broke two checks where nobody had run them yet.
    rules: {
      'no-restricted-syntax': ['error', ...['VariableDeclarator > Identifier.id', 'VariableDeclarator > ArrayPattern > Identifier', 'VariableDeclarator > ObjectPattern > Property > Identifier.value', ':function > Identifier.params'].map((at) => ({ selector: at + '[name=/^(rest|told|clocked|comes)$/]', message: 'scripts/village/clock.mjs has this name' }))],
    },
  },
  {
    files: ['**/*.{js,jsx}'],
    extends: [
      js.configs.recommended,
      reactHooks.configs.flat.recommended,
      reactRefresh.configs.vite,
    ],
    languageOptions: {
      ecmaVersion: 2020,
      globals: { ...globals.browser, __WORLD_MODELS__: 'readonly' },
      parserOptions: {
        ecmaVersion: 'latest',
        ecmaFeatures: { jsx: true },
        sourceType: 'module',
      },
    },
    rules: {
      'no-unused-vars': ['error', { varsIgnorePattern: '^[A-Z_]' }],
    },
  },
])
