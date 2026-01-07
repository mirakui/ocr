# Quickstart: PDF to Markdown CLI

## Prerequisites

- Python 3.11+
- Google Gemini API キー

## Installation

```bash
# Clone repository
git clone <repository-url>
cd ocr

# Install dependencies
pip install -e .
```

## Configuration

### API Key Setup

```bash
# Set Gemini API key
export GEMINI_API_KEY="your-api-key-here"

# Or add to shell profile (~/.bashrc, ~/.zshrc)
echo 'export GEMINI_API_KEY="your-api-key-here"' >> ~/.zshrc
```

API キーは [Google AI Studio](https://aistudio.google.com/apikey) から取得できます。

## Basic Usage

### Convert a PDF file

```bash
pdf2md document.pdf
```

出力: `document.md` (同じディレクトリ)

### Convert images in a directory

```bash
pdf2md ./scanned_pages/
```

出力: `scanned_pages.md`

### Specify output path

```bash
pdf2md document.pdf -o ~/Documents/output.md
```

## Common Options

```bash
# Show help
pdf2md --help

# Verbose output (detailed progress)
pdf2md document.pdf --verbose

# Custom DPI for PDF rendering (default: 300)
pdf2md document.pdf --dpi 150

# Increase retry attempts for unstable connections
pdf2md document.pdf --retries 5
```

## Example Output

入力PDFの内容がMarkdown形式で出力されます：

```markdown
<!-- Page 1 -->

# Document Title

This is the first paragraph of the document.

## Section 1

- Item 1
- Item 2
- Item 3

<!-- Page 2 -->

## Section 2

| Column A | Column B |
|----------|----------|
| Value 1  | Value 2  |
```

## Troubleshooting

### "GEMINI_API_KEY is not set"

```bash
export GEMINI_API_KEY="your-api-key"
```

### "File not found"

ファイルパスが正しいか確認してください：

```bash
ls -la document.pdf
```

### "Invalid PDF file"

PDFファイルが破損していないか確認してください。パスワード保護されたPDFは非対応です。

### "No image files found"

ディレクトリに PNG/JPG/JPEG ファイルが含まれているか確認してください：

```bash
ls -la ./scanned_pages/
```

## Next Steps

- [CLI Interface Contract](./contracts/cli-interface.md) - 詳細なCLIオプション
- [Data Model](./data-model.md) - 内部データ構造
- [Research](./research.md) - 技術選定の背景
