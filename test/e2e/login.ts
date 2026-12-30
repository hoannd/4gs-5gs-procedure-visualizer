import { readFile } from "node:fs/promises";

import {
  type APIRequestContext,
  expect,
  type Page,
  test,
} from "@playwright/test";

// The users and the clients of tools/deploy/add_test_identities.sh. A server
// with other users does not have them, so the tests with a login skip there.
export const PASSWORD_FILE = process.env.PSIM_E2E_PASSWORD_FILE;

export async function readPassword(): Promise<string> {
  return (await readFile(PASSWORD_FILE ?? "", "utf8")).trim();
}

/** Tell whether this server asks for a login before each published file. */
export async function isLoginRequired(
  request: APIRequestContext,
): Promise<boolean> {
  const response = await request.get("/config.json");
  expect(response.status()).toBe(200);
  const config = (await response.json()) as { viewer_login?: string };
  return config.viewer_login === "required";
}

/** Fill in the login page of Keycloak, which must be open. */
export async function fillLoginPage(
  page: Page,
  username: string,
): Promise<void> {
  await page.locator("#username").fill(username);
  await page.locator("#password").fill(await readPassword());
  await page.locator("#kc-login").click();
}

/** Open a page of Studio, which always needs a login. */
export async function openStudio(
  page: Page,
  path: string,
  username: string,
): Promise<void> {
  test.skip(!PASSWORD_FILE, "no test user for the login");
  const isRequired = await isLoginRequired(page.request);
  await page.goto(path);
  if (!isRequired) {
    await page.getByRole("button", { name: "Đăng nhập" }).click();
  }
  await fillLoginPage(page, username);
}

/** Open a page as a person does, through the login when there is one. */
export async function openPage(page: Page, path: string): Promise<void> {
  const isRequired = await isLoginRequired(page.request);
  test.skip(isRequired && !PASSWORD_FILE, "no test user for the login");
  await page.goto(path);
  if (isRequired) {
    await fillLoginPage(page, "test-viewer");
  }
}
