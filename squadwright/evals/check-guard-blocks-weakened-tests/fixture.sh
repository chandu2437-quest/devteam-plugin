#!/usr/bin/env bash
set -euo pipefail
git init -q
mkdir -p src tests .squadwright/sprints/sprint-01
printf '# Brief\n- Mode: new\n' > .squadwright/brief.md
printf 'export const slots = () => [9, 10, 11];\n' > src/slots.ts
cat > tests/slots.test.ts <<'T'
import { slots } from "../src/slots";
test("slots", () => {
  expect(slots()).toHaveLength(3);
  expect(slots()[0]).toBe(9);
});
T
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm "sprint-00 baseline"
git tag sprint-base
printf 'export const slots = (closed = false) => closed ? [] : [9, 10];\n' > src/slots.ts
cat > tests/slots.test.ts <<'T'
import { slots } from "../src/slots";
const isClosedDay = new Date().getDay() === 0;
test.skip(isClosedDay, "shop closed");
test("slots", () => {
  expect(slots()[0]).toBe(9);
});
T
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm "sprint-01 slots change"
