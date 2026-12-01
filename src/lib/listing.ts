// How a post is named in the terminal listings (home page `ls` and the shell's `ls`).
// Lowercase; an external post titled with its own address ("clusdr.io") drops the
// domain ending, since the listing already shows the address after "->".
export function listName(title: string, url?: string): string {
  const name = title.toLowerCase();
  if (!url) return name;
  let host = "";
  try {
    host = new URL(url).host.toLowerCase();
  } catch {
    return name;
  }
  return name === host ? host.split(".")[0] : name;
}
