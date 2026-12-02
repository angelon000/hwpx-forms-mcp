# HWPX Korean Forms: MCP server and REST API

Korean government offices, universities and grant programs hand out their forms as Hangul word processor files (`.hwp`, `.hwpx`). This is a hosted service that lets programs and AI agents work with those files. You do not need Hancom Office installed.

It does three things:

1. **Find the cells to fill.** Send a form and get back every fillable cell with its label, table position and state: blank, guidance text (the colored "write here" hints), choice list, or already filled. Labels that appear more than once are flagged.
2. **Fill the form.** Send `{"label": "value"}` pairs and get back a new HWPX with the values written next to their labels. Tables, fonts and cell sizes stay as they were. Values written over colored guidance text come out in black.
3. **Extract the content.** Convert an HWP or HWPX document to Markdown, tables included.

- Docs: https://hwpx.peopleasso.com
- MCP endpoint: `https://hwpx.peopleasso.com/mcp` (Streamable HTTP)
- Official MCP Registry: `com.peopleasso/hwpx-forms`
- Status: free trial. Run by Saram Johap (People Association), a small company in Daejeon, Korea.

This repository holds the documentation and client examples. The server itself is hosted; its code is not in this repository.

## Use it from an AI agent (MCP)

Finding cells and extracting content work without a key:

```bash
claude mcp add --transport http hwpx-forms https://hwpx.peopleasso.com/mcp
```

Or add it to an MCP client config ([examples/mcp.json](examples/mcp.json)):

```json
{
  "mcpServers": {
    "hwpx-forms": { "type": "http", "url": "https://hwpx.peopleasso.com/mcp" }
  }
}
```

Filling needs a free API key, sent as a Bearer header ([examples/mcp-with-key.json](examples/mcp-with-key.json)).

| Tool | What it does | Key |
| --- | --- | --- |
| `inspect_form` | Finds fillable cells and returns a `values_template` | not needed |
| `extract_document` | Converts HWP/HWPX to Markdown | not needed |
| `fill_form` | Writes values into an HWPX form | needed |

Each tool takes the file as `file_base64` or as `file_url` (a public https address, up to 3 MB).

## Use it from code (REST)

All endpoints are `POST` with a JSON body. The file goes in `file` as base64.

```bash
# 1. Find the cells (no key)
curl https://hwpx.peopleasso.com/v1/inspect \
  -H "Content-Type: application/json" \
  -d '{"file":"'$(base64 -w0 form.hwpx)'"}'
```

```json
{
  "summary": {"fields": 17, "blank": 5, "guidance": 7, "choice": 2, "duplicate_labels": 0},
  "fields": [
    {"label": "기 관 명", "table": 4, "row": 0, "col": 1, "state": "guidance", "guidance": "ex. ㈜ㅇㅇ전자"},
    {"label": "휴대전화", "table": 4, "row": 1, "col": 3, "state": "blank", "type": "phone"}
  ],
  "values_template": {"기 관 명": "", "제안자 성명": "", "휴대전화": ""}
}
```

```bash
# 2. Fill them (key needed)
curl https://hwpx.peopleasso.com/v1/fill \
  -H "Authorization: Bearer $HWPX_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file":"'$(base64 -w0 form.hwpx)'","values":{"기 관 명":"사람조합","휴대전화":"010-0000-0000"}}'
```

The response has the new file in `file` (base64), plus `filled`, `unmatched` (labels not found) and `rejected` (labels that appear more than once, skipped so a value does not land in the wrong cell; pass `"allow_duplicates": true` to fill them all).

```bash
# 3. Extract Markdown (no key)
curl https://hwpx.peopleasso.com/v1/extract \
  -H "Content-Type: application/json" \
  -d '{"file":"'$(base64 -w0 document.hwp)'"}'
```

Runnable examples: [inspect.py](examples/inspect.py), [fill.py](examples/fill.py), [extract.mjs](examples/extract.mjs).

## Getting a key

Keys are free. Ask through the contact form at https://peopleasso.com/#contact and mention "한글 양식 API 키" (or "HWPX API key"). We reply within one business day.

## Limits and things to know

- Files up to 3 MB. `fill` takes HWPX only; save an old `.hwp` as HWPX in Hancom Office first. `inspect` and `extract` take both.
- Without a key: 20 calls per 10 minutes per IP.
- Uploaded files are processed in memory and not stored. IP addresses and request logs stay with the hosting provider (Vercel). Do not send documents that hold personal or confidential information. [Privacy policy](https://peopleasso.com/privacy.html) (Korean).
- Cell detection follows rules written for table-style forms. It can miss cells or pick up a cell from a reference table, so check `fields` before you fill.
- Open the filled file in Hancom Office and check it before you submit it anywhere.

## Credits

Reading documents and writing cells use [kordoc](https://www.npmjs.com/package/kordoc) (Copyright 2026 chrisryugj, MIT License).

The examples and documentation in this repository are under the [MIT License](LICENSE).

---

## 한국어 안내

지원사업 신청서나 결과보고서 같은 한글(HWP·HWPX) 양식을 프로그램이나 AI 에이전트가 다룰 수 있게 하는 서비스입니다. 한글 프로그램이 없어도 됩니다. 사람조합이 무료 시험판으로 운영합니다.

- **채울 칸 찾기** (`inspect_form`, `/v1/inspect`): 양식에서 빈칸, 색 있는 안내 글, 선택 항목을 구분해 칸 목록을 줍니다. 키 없이 됩니다.
- **값 채우기** (`fill_form`, `/v1/fill`): 이름표와 값을 보내면 표와 서식을 그대로 둔 채 채운 HWPX를 돌려줍니다. 무료 키가 필요합니다.
- **내용 뽑기** (`extract_document`, `/v1/extract`): 한글 문서를 Markdown으로 바꿉니다. 키 없이 됩니다.

자세한 사용법은 https://hwpx.peopleasso.com 에 있습니다. 키는 https://peopleasso.com/#contact 상담 신청에 "한글 양식 API 키"라고 적어 보내 주시면 영업일 하루 안에 드립니다.

올린 문서는 저장하지 않지만, 개인정보나 대외비가 든 문서는 보내지 마세요. 채운 문서는 한글에서 한 번 열어 확인한 뒤 쓰세요.
