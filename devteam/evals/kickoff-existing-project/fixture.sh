#!/usr/bin/env bash
set -euo pipefail
git init -q
mkdir -p src/routes tests
cat > package.json <<'J'
{ "name": "notes-app", "version": "0.3.0", "scripts": { "dev": "node src/server.js", "test": "node --test" } }
J
printf 'const http = require("http");\nhttp.createServer((q, r) => r.end("notes")).listen(3000);\n' > src/server.js
printf 'module.exports = (req, res) => res.end("list");\n' > src/routes/notes.js
printf 'const t = require("node:test");\nt.test("ok", () => {});\n' > tests/notes.test.js
printf '# Notes app\nHalf-built note taking app.\n' > README.md
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm "start notes app"
printf 'module.exports.search = () => [];\n' > src/routes/search.js
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm "add search stub"
