// commitlint 21 configuration for NC-CUDP-009 (Part 3, section 10.2).
import { existsSync, readFileSync, readdirSync } from 'node:fs';

const AREA_SCOPES = ['yang', 'register', 'deploy', 'tools', 'integration', 'e2e', 'deps', 'repo'];
const PROJECT = 'psim';

// The registers arrive with PRE-04 and apps/ arrives with R0-01.
// Until then a missing file adds no scope, so the check is stricter, not weaker.
const readIfPresent = (path) => (existsSync(path) ? readFileSync(path, 'utf8') : '');

function listScopes() {
  const components = [...readIfPresent('docs/register/component_register.yaml').matchAll(/^\s*-?\s*code:\s*([A-Z0-9-]+)\s*$/gm)]
    .map((m) => m[1].toLowerCase());
  const documents = [...readIfPresent('docs/register/document_register.yaml').matchAll(/^\s*-\s*id:\s*([A-Z0-9-]+)\s*$/gm)]
    .map((m) => m[1].toLowerCase());
  const binaries = existsSync('apps')
    ? readdirSync('apps', { withFileTypes: true })
      .filter((d) => d.isDirectory())
      .map((d) => d.name.replaceAll('_', '-'))
    : [];
  return [...components, ...binaries, PROJECT, ...documents, ...AREA_SCOPES];
}

export default {
  extends: ['@commitlint/config-conventional'],
  defaultIgnores: false,
  // fixup!, squash! and amend! commits are allowed only on the developer machine,
  // because the squash merge removes them. CI sets CI=true.
  ignores: [(message) => !process.env.CI && /^(fixup|squash|amend)! /.test(message)],
  plugins: [{
    rules: {
      'header-no-issue-key': (parsed) => [
        !/[A-Z][A-Z0-9]{1,9}-[1-9][0-9]*/.test(parsed.header ?? ''),
        'the issue key belongs in the Refs footer, not in the header',
      ],
      'message-ascii-only': (parsed) => [
        // eslint-disable-next-line no-control-regex
        /^[\x00-\x7f]*$/.test(parsed.raw ?? ''),
        'the commit message must have ASCII characters only',
      ],
      'refs-psim-issue': (parsed) => [
        /^Refs: PSIM-[1-9][0-9]*$/m.test(parsed.raw ?? ''),
        'the footer must have a line "Refs: PSIM-<n>"',
      ],
    },
  }],
  rules: {
    'header-max-length': [2, 'always', 72],
    'scope-case': [2, 'always', 'lower-case'],
    'scope-enum': () => [2, 'always', listScopes()],
    'trailer-exists': [2, 'always', 'Refs:'],
    'header-no-issue-key': [2, 'always'],
    'message-ascii-only': [2, 'always'],
    'refs-psim-issue': [2, 'always'],
  },
};
