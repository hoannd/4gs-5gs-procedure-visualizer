/**
 * Put a text on the clipboard. Returns false when the browser refuses.
 *
 * The modern way needs HTTPS or localhost. A server in a closed network can
 * have only HTTP, so there is an older way too.
 */
export async function copyText(text: string): Promise<boolean> {
  if (window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // The browser did not give the permission. The older way needs none.
    }
  }
  return copyByCommand(text);
}

function copyByCommand(text: string): boolean {
  let isDone = false;
  const handleCopy = (event: ClipboardEvent) => {
    event.clipboardData?.setData("text/plain", text);
    event.preventDefault();
    event.stopImmediatePropagation();
    isDone = event.clipboardData !== null;
  };
  // It must run before the views, which have their own way to copy.
  document.addEventListener("copy", handleCopy, true);
  try {
    // eslint-disable-next-line @typescript-eslint/no-deprecated -- no other way without HTTPS
    document.execCommand("copy");
  } finally {
    document.removeEventListener("copy", handleCopy, true);
  }
  return isDone;
}
