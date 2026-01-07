# CLI Interface Contract: pdf2md

**Date**: 2026-01-07
**Feature**: 001-pdf-to-markdown-cli

## Command Overview

```
pdf2md [OPTIONS] INPUT
```

## Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `INPUT` | Path | Yes | PDFファイルパスまたは画像ディレクトリパス |

## Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--output` | `-o` | Path | auto | 出力Markdownファイルパス |
| `--dpi` | | Integer | 300 | PDF→画像変換のDPI |
| `--retries` | `-r` | Integer | 3 | API失敗時のリトライ回数 |
| `--help` | `-h` | Flag | | ヘルプ表示 |
| `--version` | `-V` | Flag | | バージョン表示 |
| `--verbose` | `-v` | Flag | | 詳細ログ出力 |

## Usage Examples

### Basic: PDF to Markdown
```bash
pdf2md document.pdf
# Output: document.md (same directory)
```

### Specify output path
```bash
pdf2md document.pdf -o output/result.md
```

### Image directory to Markdown
```bash
pdf2md ./scanned_pages/
# Output: scanned_pages.md
```

### With options
```bash
pdf2md document.pdf --dpi 150 --retries 5 --verbose
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success (全ページ変換成功) |
| 0 | Partial success (一部ページ失敗、警告表示) |
| 1 | Error (入力ファイル不正、API設定不備等) |
| 2 | Fatal error (予期しないエラー) |

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Google Gemini API キー |

## Output Format

### stdout (通常出力)
```
Converting document.pdf (10 pages)...
[1/10] Processing page 1... done
[2/10] Processing page 2... done
...
[10/10] Processing page 10... done

✓ Conversion complete: document.md
  - Total pages: 10
  - Successful: 10
  - Failed: 0
```

### stdout (部分失敗)
```
Converting document.pdf (10 pages)...
[1/10] Processing page 1... done
[2/10] Processing page 2... failed (retry 1/3)
[2/10] Processing page 2... failed (retry 2/3)
[2/10] Processing page 2... failed (retry 3/3)
[2/10] Processing page 2... skipped
...

⚠ Conversion complete with warnings: document.md
  - Total pages: 10
  - Successful: 9
  - Failed: 1 (page 2)
```

### stderr (エラー)
```
Error: File not found: nonexistent.pdf
Error: Invalid PDF file: corrupted.pdf
Error: GEMINI_API_KEY environment variable is not set
Error: No image files found in directory: empty_folder/
```

## Generated Markdown Format

```markdown
<!-- Page 1 -->

# Document Title

Content from page 1...

<!-- Page 2 -->

## Section Header

Content from page 2...

<!-- Page 3: Conversion failed -->

<!-- Page 4 -->

More content...
```
