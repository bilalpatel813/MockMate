import assert from "node:assert/strict";
import test from "node:test";
import axios, { AxiosError } from "axios";

let handler;
axios.defaults.adapter = (config) => handler(config);
const { api, setTokens, getTokens, clearTokens, refreshTokens, logout, onSessionExpired } =
  await import("../src/lib/api.ts");

const response = (config, data, status = 200) => ({ config, data, status, statusText: "", headers: {} });
const failure = (config, status, data) => {
  throw new AxiosError("Request failed", undefined, config, undefined, response(config, data, status));
};
const expired = { error: { code: "token_not_valid", details: { detail: "Token is invalid." } } };
const wait = () => {
  let resolve;
  const promise = new Promise((done) => { resolve = done; });
  return { promise, resolve };
};

test("concurrent 401s share one rotation and unwrap responses", async () => {
  clearTokens();
  setTokens({ access: "old", refresh: "refresh-old" });
  let refreshes = 0;
  const gate = wait();
  handler = async (config) => {
    if (config.url === "/auth/token/refresh/") {
      refreshes++;
      assert.deepEqual(JSON.parse(config.data), { refresh: "refresh-old" });
      await gate.promise;
      return response(config, { data: { access: "new", refresh: "refresh-new" } });
    }
    if (config.headers.get("Authorization") === "Bearer old") return failure(config, 401, expired);
    assert.equal(config.headers.get("Authorization"), "Bearer new");
    return response(config, { data: { ok: true } });
  };
  const requests = [api.get("/profiles/me/"), api.get("/interviews/")];
  await new Promise((resolve) => setTimeout(resolve, 10));
  gate.resolve();
  const results = await Promise.all(requests);
  assert.equal(refreshes, 1);
  assert.deepEqual(results.map((result) => result.data), [{ ok: true }, { ok: true }]);
  assert.deepEqual(getTokens(), { access: "new", refresh: "refresh-new" });
});

test("refresh failure expires once and exposes backend errors", async () => {
  clearTokens();
  setTokens({ access: "old", refresh: "bad" });
  let events = 0;
  const unsubscribe = onSessionExpired(() => { events++; });
  handler = async (config) => failure(config, 401, expired);
  const results = await Promise.allSettled([api.get("/one/"), api.get("/two/")]);
  assert.equal(events, 1);
  assert.equal(getTokens(), null);
  assert.equal(results[0].reason.status, 401);
  assert.equal(results[0].reason.code, "token_not_valid");
  assert.equal(results[0].reason.message, "Token is invalid.");
  unsubscribe();
});

test("an old refresh cannot restore or expire a replacement session", async () => {
  clearTokens();
  setTokens({ access: "old", refresh: "old-refresh" });
  let events = 0;
  const unsubscribe = onSessionExpired(() => { events++; });
  const gate = wait();
  handler = async (config) => {
    await gate.promise;
    return response(config, { data: { access: "rotated", refresh: "rotated-refresh" } });
  };
  const pending = refreshTokens();
  setTokens({ access: "replacement", refresh: "replacement-refresh" });
  gate.resolve();
  await assert.rejects(pending, /Session changed/);
  assert.deepEqual(getTokens(), { access: "replacement", refresh: "replacement-refresh" });
  assert.equal(events, 0);
  unsubscribe();
});

test("a late 401 reuses the rotated token rather than rotating twice", async () => {
  clearTokens();
  setTokens({ access: "old", refresh: "old-refresh" });
  const late = wait();
  let refreshes = 0;
  handler = async (config) => {
    if (config.url === "/auth/token/refresh/") {
      refreshes++;
      return response(config, { data: { access: "new", refresh: "new-refresh" } });
    }
    if (config.headers.get("Authorization") === "Bearer old") {
      if (config.url === "/late/") await late.promise;
      return failure(config, 401, expired);
    }
    return response(config, { data: "ok" });
  };
  const first = api.get("/first/");
  const second = api.get("/late/");
  await first;
  late.resolve();
  assert.equal((await second).data, "ok");
  assert.equal(refreshes, 1);
});

test("logout clears local tokens and retries with a rotated refresh after an expired access token", async () => {
  clearTokens();
  setTokens({ access: "old", refresh: "old-refresh" });
  const calls = [];
  handler = async (config) => {
    calls.push([config.url, config.headers.get("Authorization"), JSON.parse(config.data)]);
    if (calls.length === 1) return failure(config, 401, expired);
    if (calls.length === 2) return response(config, { data: { access: "new", refresh: "new-refresh" } });
    return response(config, { data: { message: "Logged out." } });
  };
  await logout();
  assert.equal(getTokens(), null);
  assert.deepEqual(calls, [
    ["/auth/logout/", "Bearer old", { refresh: "old-refresh" }],
    ["/auth/token/refresh/", undefined, { refresh: "old-refresh" }],
    ["/auth/logout/", "Bearer new", { refresh: "new-refresh" }],
  ]);
});

test("public and non-envelope responses are preserved; external URLs are rejected", async () => {
  clearTokens();
  setTokens({ access: "access", refresh: "refresh" });
  handler = async (config) => {
    assert.equal(config.headers.get("Authorization"), undefined);
    return response(config, { plain: true });
  };
  assert.deepEqual((await api.post("/auth/login/", {})).data, { plain: true });
  handler = async (config) => failure(config, 401, expired);
  await assert.rejects(api.post("/auth/login/", {}), /Token is invalid/);
  assert.deepEqual(getTokens(), { access: "access", refresh: "refresh" });
  await assert.rejects(api.get("https://example.com/"), /configured base URL/);
});
