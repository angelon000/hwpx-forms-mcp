// Convert an HWP/HWPX document to Markdown. No API key needed. Node 18+.
//   node extract.mjs document.hwp
import { readFile } from "node:fs/promises";

const file = (await readFile(process.argv[2])).toString("base64");
const res = await fetch("https://hwpx.peopleasso.com/v1/extract", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ file }),
});
const data = await res.json();
if (!data.ok) throw new Error(JSON.stringify(data.error));
console.log(data.markdown);
