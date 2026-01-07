# Data Model: PDF to Markdown CLI

**Date**: 2026-01-07
**Feature**: 001-pdf-to-markdown-cli

## Entities

### InputSource

変換元となる入力ソース。PDFファイルまたは画像ディレクトリ。

```python
@dataclass
class InputSource:
    path: Path                    # 入力パス（ファイルまたはディレクトリ）
    source_type: SourceType       # PDF | IMAGE_DIR

class SourceType(Enum):
    PDF = "pdf"
    IMAGE_DIR = "image_dir"
```

**Validation rules**:
- パスが存在すること
- PDFの場合: `.pdf`拡張子、有効なPDFファイル
- ディレクトリの場合: 少なくとも1つの画像ファイル（PNG/JPG/JPEG）を含む

### Page

処理単位となる1ページ分のデータ。

```python
@dataclass
class Page:
    index: int                    # 0-based ページ番号
    image: PIL.Image.Image        # ページ画像（RGB）
    source_name: str              # 元ファイル名（デバッグ用）
```

**Lifecycle**:
1. Created: PDF/画像から読み込み
2. Processing: Gemini APIに送信中
3. Completed: Markdown変換完了
4. Failed: 3回リトライ後も失敗

### PageResult

1ページの変換結果。

```python
@dataclass
class PageResult:
    page_index: int               # 対応するページ番号
    status: PageStatus            # SUCCESS | FAILED
    markdown: str | None          # 成功時のMarkdown内容
    error: str | None             # 失敗時のエラーメッセージ

class PageStatus(Enum):
    SUCCESS = "success"
    FAILED = "failed"
```

### ConversionResult

全体の変換結果。

```python
@dataclass
class ConversionResult:
    input_source: InputSource
    total_pages: int
    successful_pages: int
    failed_pages: int
    page_results: list[PageResult]
    output_path: Path | None      # 出力先パス（成功時）
```

### ConversionConfig

変換設定。

```python
@dataclass
class ConversionConfig:
    output_path: Path | None      # 出力先（Noneの場合は自動生成）
    max_retries: int = 3          # リトライ回数
    retry_delay: float = 1.0      # 初回リトライ遅延（秒）
    dpi: int = 300                # PDF→画像変換のDPI
```

## State Transitions

### Page Processing State Machine

```
┌─────────┐
│ Created │
└────┬────┘
     │ process()
     ▼
┌─────────────┐
│ Processing  │◄─────────┐
└──────┬──────┘          │
       │                 │ retry (count < 3)
       ▼                 │
   ┌───────┐             │
   │Success│──────────────────► Completed
   │  ?    │             │
   └───┬───┘             │
       │ No              │
       ▼                 │
   ┌────────┐            │
   │Retries │────────────┘
   │ < 3 ?  │
   └───┬────┘
       │ No
       ▼
┌──────────┐
│  Failed  │
└──────────┘
```

## Relationships

```
InputSource (1) ──────► (N) Page
                              │
                              │ converts to
                              ▼
                        PageResult
                              │
                              │ aggregates to
                              ▼
ConversionConfig ─────► ConversionResult
```

## File Format Specifications

### Input: PDF
- 標準的なPDFファイル（PDF 1.0-2.0）
- パスワード保護されたPDFは非対応

### Input: Image Directory
- サポート形式: PNG, JPG, JPEG
- ファイル名でソート（自然順）
- 例: `page_001.png`, `page_002.png`, ...

### Output: Markdown
- UTF-8エンコーディング
- ページ区切り: `<!-- Page N -->`
- 失敗ページ: `<!-- Page N: Conversion failed -->`
