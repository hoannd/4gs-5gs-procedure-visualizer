/** Leave the application for another page. Tests replace this function. */
export function openAddress(address: URL): void {
  window.location.assign(address);
}
