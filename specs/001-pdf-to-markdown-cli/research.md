# Research: PDF to Markdown CLI

**Date**: 2026-01-07
**Feature**: 001-pdf-to-markdown-cli

## Technology Decisions

### 1. Gemini API Model Selection

**Decision**: `gemini-2.5-flash`

**Rationale**:
- 95%+ accuracy for printed text, 85%+ for handwritten content
- Handles complex layouts, tables, charts, diagrams
- Cost-effective: ~100 pages for $0.01
- Supports both image and PDF input natively

**Alternatives considered**:
- `gemini-2.5-pro`: 23% better accuracy but 3-5x slower and more expensive. Overkill for typical PDFs.
- `gemini-1.5-flash`: Previous generation, superseded by 2.5

### 2. Python SDK for Gemini

**Decision**: `google-genai` package (新SDK)

**Rationale**:
- `google-generativeai` は非推奨（deprecated）
- `google-genai` が現在の公式SDK
- シンプルなAPI設計

**Code pattern**:
```python
from google import genai
from google.genai import types

client = genai.Client(api_key='YOUR_API_KEY')
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=[types.Part.from_bytes(data=image_bytes, mime_type='image/png'),
              'Convert to Markdown']
)
```

### 3. PDF to Image Library

**Decision**: `pypdfium2`

**Rationale**:
- **外部依存なし**: pdf2imageはPoppler必須（Windows困難）、pypdfium2はバイナリ同梱
- **ライセンス**: Apache-2.0/BSD-3（商用利用可能）。PyMuPDFはAGPL-3.0で制約大
- **クロスプラットフォーム**: Windows/macOS/Linux全て `pip install` のみで動作
- **パフォーマンス**: PyMuPDFに匹敵する速度

**Alternatives considered**:
- `pdf2image`: Poppler依存でWindowsセットアップが困難
- `PyMuPDF (fitz)`: AGPL-3.0ライセンスが制約となる

**Code pattern**:
```python
import pypdfium2 as pdfium

def extract_pages(pdf_path: str, dpi: int = 300):
    scale = dpi / 72
    with pdfium.PdfDocument(pdf_path) as pdf:
        for page in pdf:
            bitmap = page.render(scale=scale)
            yield bitmap.to_pil()
```

### 4. CLI Framework

**Decision**: `click`

**Rationale**:
- Pythonの標準的なCLIフレームワーク
- デコレータベースでシンプル
- 自動ヘルプ生成、型変換、バリデーション内蔵

**Alternatives considered**:
- `argparse`: 標準ライブラリだが冗長
- `typer`: click上に構築、型ヒント活用だが追加依存

### 5. Rate Limits & Retry Strategy

**Gemini API limits (Free tier)**:
- 10 RPM (requests per minute)
- 250K TPM (tokens per minute)

**Gemini API limits (Paid Tier 1)**:
- 300 RPM
- 1M TPM

**Decision**: 3回リトライ、指数バックオフ

**Implementation**:
- 初回失敗: 1秒待機
- 2回目失敗: 2秒待機
- 3回目失敗: 4秒待機
- それでも失敗: スキップして次ページへ

## Prompting Strategy

**Decision**: シンプルな指示文

```python
PROMPT = """
Convert this document page to Markdown format.
- Preserve headings with # levels based on visual hierarchy
- Format tables in Markdown syntax
- Maintain lists (bullet and numbered), bold, and italic formatting
- Output only Markdown content, no explanations or code blocks
"""
```

**Key practices**:
- Gemini 2.5は短いプロンプトで良好に動作
- 複雑なドキュメントはページ単位で処理して結合（仕様通り）
- コードブロックラッパー ```` ```markdown ```` が出力された場合は後処理で除去

## Dependencies Summary

```toml
[project]
dependencies = [
    "google-genai>=1.0.0",
    "pypdfium2>=4.0.0",
    "Pillow>=10.0.0",
    "click>=8.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-mock>=3.0.0",
]
```

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| API rate limiting | ページ間に遅延挿入、指数バックオフ |
| 大容量PDF処理時間 | ページ単位逐次処理、進捗表示 |
| Gemini出力のMarkdown品質ばらつき | 後処理で不要なラッパー除去 |
| ネットワーク障害 | リトライ機構、部分出力許容 |

## Sources

- [Google Gen AI Python SDK](https://github.com/googleapis/python-genai)
- [Gemini API - Document Understanding](https://ai.google.dev/gemini-api/docs/document-processing)
- [Gemini API - Vision](https://ai.google.dev/gemini-api/docs/vision?lang=python)
- [Gemini API - Rate Limits](https://ai.google.dev/gemini-api/docs/rate-limits)
- [pypdfium2 GitHub](https://github.com/pypdfium2-team/pypdfium2)
