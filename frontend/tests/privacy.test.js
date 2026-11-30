import { test } from "node:test";
import assert from "node:assert/strict";
import { scrub } from "../src/privacy.js";
test("strips private request fields and nested values while preserving trace IDs", () => {
  const cleaned = scrub({user:{email:"private@example.com"},request:{url:"https://user:pass@example.com/checkout?token=secret#private",headers:{Authorization:"Bearer abc"},data:"private"}, contexts:{trace:{trace_id:"123"}},exception:{values:[{value:"private@example.com Bearer abc"}]}});
  assert.equal(cleaned.user, undefined);
  assert.deepEqual(cleaned.request, {url:"https://example.com/checkout"});
  assert.equal(cleaned.contexts.trace.trace_id, "123");
  assert.equal(cleaned.exception.values[0].value, "[email] [credential]");
});
